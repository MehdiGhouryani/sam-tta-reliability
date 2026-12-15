"""Single-case execution adapter for the pinned SAM-TTA update sequence."""

from __future__ import annotations

from typing import Any, Callable, Mapping

from .controller import CandidateEvaluation, PredictionOutcome
from .features import build_prediction_features
from .samtta_adapter import run_samtta_prediction_trial, update_w_max


def _single_mask_logits(values: Any, name: str) -> Any:
    if not isinstance(values, (list, tuple)) or len(values) != 1:
        raise ValueError(f"Track B expects exactly one {name} per image prompt")
    logits = values[0]
    if logits.ndim == 3 and logits.shape[0] == 1:
        logits = logits.squeeze(0)
    if logits.ndim != 2:
        raise ValueError(f"{name} must resolve to one 2-D mask")
    return logits


def _restore_module_modes(module: Any, modes: Mapping[str, bool]) -> None:
    for name, child in module.named_modules():
        child.training = modes[name]


def run_pinned_samtta_case(
    image: Any,
    prompt: Any,
    *,
    state_registry: Mapping[str, Any],
    fabric: Any,
    dice_loss: Callable[[Any, Any], Any],
    feature_alignment_loss: Callable[..., Any],
    momentum_update: Callable[..., Any],
    decide_features: Callable[[Mapping[str, float]], Any],
    min_component_area: int = 16,
    connectivity: int = 4,
    include_rng: bool = True,
) -> PredictionOutcome:
    """Run one SAM-TTA update behind an atomic commit / rollback decision.

    image: one transformed CHW RGB tensor.
    prompt: one SAM-compatible box tensor or point tuple from TrackBManifestDataset.
    No Ground Truth or evaluator object is accepted.
    """
    import torch

    required = {
        "student", "anchor", "sbct", "optimizer",
        "sbct_optimizer", "scheduler", "counters",
    }
    if set(state_registry) != required:
        raise ValueError("state_registry must be the complete seven-component SAM-TTA registry")
    if not callable(getattr(fabric, "to_device", None)):
        raise TypeError("fabric must expose to_device()")
    if not all(callable(item) for item in (
        dice_loss, feature_alignment_loss, momentum_update, decide_features
    )):
        raise TypeError("loss, EMA, and decision callbacks must be callable")
    if not isinstance(image, torch.Tensor) or image.ndim != 3 or image.shape[0] != 3:
        raise ValueError("image must be a single CHW RGB tensor")
    if image.shape[1] <= 0 or image.shape[2] <= 0 or not image.is_floating_point():
        raise ValueError("image must have positive spatial dimensions and floating-point pixels")
    image = fabric.to_device(image)
    if not torch.isfinite(image).all():
        raise FloatingPointError("image contains non-finite pixel values")

    if isinstance(prompt, torch.Tensor):
        if prompt.shape != (1, 4):
            raise ValueError("box prompt must have shape [1, 4]")
        prompt = fabric.to_device(prompt)
        if not torch.isfinite(prompt).all():
            raise FloatingPointError("box prompt contains non-finite coordinates")
    elif isinstance(prompt, tuple) and len(prompt) == 2:
        point_coords, point_labels = prompt
        if (
            not isinstance(point_coords, torch.Tensor)
            or not isinstance(point_labels, torch.Tensor)
            or point_coords.ndim != 3
            or point_coords.shape[0] != 1
            or point_coords.shape[2] != 2
            or point_labels.shape != point_coords.shape[:2]
            or point_labels.dtype not in (torch.int32, torch.int64)
        ):
            raise ValueError("point prompt must contain [1, N, 2] coordinates and [1, N] labels")
        prompt = (fabric.to_device(point_coords), fabric.to_device(point_labels))
        if not torch.isfinite(prompt[0]).all():
            raise FloatingPointError("point prompt contains non-finite coordinates")
        allowed_labels = torch.tensor(
            [0, 1], dtype=prompt[1].dtype, device=prompt[1].device
        )
        if not torch.isin(prompt[1], allowed_labels).all():
            raise ValueError("point prompt labels must be 0 or 1")
    else:
        raise TypeError("prompt must be one SAM box tensor or point (coordinates, labels) tuple")

    if type(min_component_area) is not int or min_component_area < 1:
        raise ValueError("min_component_area must be a positive integer")
    if type(connectivity) is not int or connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8")

    student = state_registry["student"]
    anchor = state_registry["anchor"]
    sbct = state_registry["sbct"]
    optimizer = state_registry["optimizer"]
    sbct_optimizer = state_registry["sbct_optimizer"]
    scheduler = state_registry["scheduler"]
    counters = state_registry["counters"]

    student_parameters = list(student.parameters())
    anchor_parameters = list(anchor.parameters())
    if len(student_parameters) != len(anchor_parameters) or any(
        student_param.shape != anchor_param.shape
        for student_param, anchor_param in zip(student_parameters, anchor_parameters)
    ):
        raise ValueError("student and anchor parameter structures must match for EMA")

    def trial() -> CandidateEvaluation:
        transformed, _ = sbct(image)
        transformed_batch = transformed.unsqueeze(0)

        pre_modes = {
            name: bool(child.training)
            for name, child in student.named_modules()
        }
        try:
            student.eval()
            with torch.no_grad():
                _, pre_masks, pre_ious, _ = student(transformed_batch, [prompt])
                if len(pre_ious) != 1:
                    raise ValueError("Track B expects one pre-update IoU score per case")
                pre_logits = _single_mask_logits(
                    pre_masks, "pre-update prediction"
                ).detach().clone()
                pre_iou = torch.clamp(pre_ious[0].detach(), min=0, max=1).mean()
        finally:
            _restore_module_modes(student, pre_modes)

        if not torch.isfinite(pre_logits).all():
            raise FloatingPointError("pre-update SAM prediction contains non-finite values")

        with torch.no_grad():
            anchor_embeds, anchor_masks, _, anchor_res_masks = anchor(
                transformed_batch, [prompt]
            )
        student_embeds, student_masks, student_ious, student_res_masks = student(
            transformed_batch, [prompt]
        )

        if (
            len(anchor_embeds) != 1
            or len(student_embeds) != 1
            or len(anchor_masks) != 1
            or len(student_masks) != 1
            or len(student_ious) != 1
            or len(anchor_res_masks) != 1
            or len(student_res_masks) != 1
        ):
            raise ValueError("Track B expects one prediction and one IoU score per case")

        loss_ent = torch.zeros((), device=fabric.device)
        loss_dice = torch.zeros((), device=fabric.device)
        loss_iou = torch.zeros((), device=fabric.device)

        for pred_mask, anchor_mask, iou_prediction, anchor_res, pred_res in zip(
            student_masks, anchor_masks, student_ious, anchor_res_masks, student_res_masks
        ):
            if pred_mask.shape != anchor_mask.shape or pred_res.shape != anchor_res.shape:
                raise ValueError("student and anchor mask tensors must have matching shapes")
            iou_prediction = torch.clamp(iou_prediction, min=0, max=1)
            iou_score = iou_prediction.mean()
            loss_ent = loss_ent + feature_alignment_loss(
                anchor_embeds[0].detach(),
                student_embeds[0],
                temp=iou_score.detach(),
            )
            anchor_mask = (anchor_mask > 0.0).float()
            anchor_res = (anchor_res > 0.0).float()
            weight = -torch.log(torch.clamp(1.0 - iou_score.detach(), min=1e-6))
            denominator = update_w_max(counters, weight)
            weighted = weight / denominator
            loss_dice = loss_dice + dice_loss(pred_mask, anchor_mask) * weighted
            loss_dice = loss_dice + dice_loss(pred_res, anchor_res) * weighted
            loss_iou = loss_iou + (1.0 - iou_prediction.mean())

        loss_total = loss_iou + loss_dice / 2.0 + loss_ent
        if loss_total.ndim != 0:
            raise ValueError("SAM-TTA total loss must be a scalar")
        if not torch.isfinite(loss_total).all():
            raise FloatingPointError("SAM-TTA candidate loss is non-finite")
        fabric.backward(loss_total)
        optimizer.step()
        sbct_optimizer.step()
        scheduler.step()
        optimizer.zero_grad()
        sbct_optimizer.zero_grad()
        momentum_update(student, anchor, momentum=0.95)

        modes = {
            name: bool(child.training)
            for name, child in student.named_modules()
        }
        try:
            student.eval()
            with torch.no_grad():
                candidate_input, _ = sbct(image)
                _, candidate_masks, candidate_ious, _ = student(
                    candidate_input.unsqueeze(0), [prompt]
                )
                if len(candidate_ious) != 1:
                    raise ValueError("Track B expects one candidate IoU score per case")
                candidate_logits = _single_mask_logits(
                    candidate_masks, "candidate prediction"
                ).detach().clone()
                if not torch.isfinite(candidate_logits).all():
                    raise FloatingPointError("candidate SAM prediction contains non-finite values")
                candidate_iou = torch.clamp(
                    candidate_ious[0].detach(), min=0, max=1
                ).mean()
        finally:
            _restore_module_modes(student, modes)

        pre_mask = (pre_logits > 0.5).to(dtype=torch.uint8)
        candidate_mask = (candidate_logits > 0.5).to(dtype=torch.uint8)
        features = build_prediction_features(
            pre_mask,
            candidate_mask,
            pre_update_iou=float(pre_iou.item()),
            candidate_iou=float(candidate_iou.item()),
            candidate_probabilities=torch.sigmoid(candidate_logits),
            min_component_area=min_component_area,
            connectivity=connectivity,
        )
        return CandidateEvaluation(
            pre_update_prediction=pre_mask,
            candidate_prediction=candidate_mask,
            features=features,
        )

    return run_samtta_prediction_trial(
        state_registry,
        trial=trial,
        decide_features=decide_features,
        include_rng=include_rng,
    )
