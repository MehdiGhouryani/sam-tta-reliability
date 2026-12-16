#!/usr/bin/env python3
"""Run a one-device, Ground-Truth-blind SAM-TTA integration smoke test."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import sys


PINNED_UPSTREAM = "f69bcdbade016dd2508352ea7e247a82aaa74c7f"


def _resolve_upstream_config(root: Path, config: str) -> str:
    path = Path(config)
    resolved = (path if path.is_absolute() else root / path).resolve()
    try:
        relative = resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError("config must be inside the pinned upstream checkout") from exc
    if resolved.suffix != ".py" or not resolved.is_file():
        raise ValueError("config must be an existing upstream Python file")
    if not all(part.isidentifier() for part in relative.with_suffix("").parts):
        raise ValueError("config path must be importable")
    return relative.as_posix()


def _verify_upstream(root: Path) -> str:
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(root), *args], text=True, stderr=subprocess.STDOUT
        ).strip()

    try:
        revision = git("rev-parse", "HEAD")
        if revision != PINNED_UPSTREAM:
            raise ValueError(f"unexpected upstream revision: {revision}")
        dirty = git("status", "--porcelain", "--untracked-files=no")
        if dirty:
            raise ValueError(f"upstream tracked files have local changes: {dirty}")
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("cannot verify upstream git checkout") from exc
    return revision


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _prepare_output_artifacts(
    output: Path, *, overwrite: bool = False
) -> tuple[Path, Path, Path, Path]:
    """Create known outputs without silently destroying an earlier smoke run."""
    output.mkdir(parents=True, exist_ok=True)
    selected = output / "selected"
    pre_update = output / "pre_update"
    candidate = output / "candidate"
    results = output / "cases.jsonl"
    known_paths = (selected, pre_update, candidate, results)
    existing = [path for path in known_paths if path.exists()]
    if existing and not overwrite:
        names = ", ".join(path.name for path in existing)
        raise FileExistsError(
            f"smoke artifacts already exist ({names}); choose a new --output or pass --overwrite"
        )
    if overwrite:
        for path in existing:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
    for directory in (selected, pre_update, candidate):
        directory.mkdir(parents=True, exist_ok=True)
    return selected, pre_update, candidate, results


def _single_prompt_kind(cases) -> str:
    """Require one prompt type per controlled Track B smoke stream."""
    kinds = {case.prompt.kind for case in cases}
    if not kinds:
        raise ValueError("Track B manifest contains no cases")
    if len(kinds) != 1:
        raise ValueError("one Track B manifest must use a single prompt kind")
    return next(iter(kinds))


def _read_rgb(path: Path):
    import cv2

    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return None if image is None else cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def _snapshot_digest(snapshot, *, stream_step_override=None) -> str:
    import torch

    digest = hashlib.sha256()
    states = dict(snapshot.component_states)
    if stream_step_override is not None:
        counters = dict(states["counters"])
        counters["stream_step"] = stream_step_override
        states["counters"] = counters

    def visit(value):
        if torch.is_tensor(value):
            tensor = value.detach().cpu().contiguous()
            digest.update(str((tensor.dtype, tuple(tensor.shape))).encode())
            digest.update(tensor.reshape(-1).view(torch.uint8).numpy().tobytes())
        elif hasattr(value, "dtype") and hasattr(value, "shape") and hasattr(value, "tobytes"):
            digest.update(str((value.dtype, tuple(value.shape))).encode())
            digest.update(value.tobytes())
        elif isinstance(value, dict):
            for key in sorted(value, key=str):
                visit(key)
                visit(value[key])
            metadata = getattr(value, "_metadata", None)
            if metadata is not None:
                visit(metadata)
        elif isinstance(value, (list, tuple)):
            for item in value:
                visit(item)
        else:
            digest.update(repr(value).encode())

    visit(states)
    visit(snapshot.training_modes)
    visit(snapshot.module_runtime)
    visit(snapshot.rng_state)
    return digest.hexdigest()


def _save_mask(path: Path, mask) -> None:
    from PIL import Image

    array = mask.detach().cpu().numpy()
    Image.fromarray((array.astype("uint8") * 255)).save(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-root", type=Path, required=True)
    parser.add_argument("--cfg", default="configs/config.py")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--checkpoint-dir", type=Path)
    parser.add_argument("--checkpoint-sha256")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--image-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("output/track_b_smoke"))
    parser.add_argument("--gpu-ids", default="0")
    parser.add_argument("--max-cases", type=int, default=1)
    parser.add_argument("--decision", choices=("accept", "reject"), default="reject")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace only this script's known output artifacts",
    )
    args = parser.parse_args()

    upstream_root = args.upstream_root.resolve()
    if not (upstream_root / "methods" / "adaptation_samtta.py").is_file():
        parser.error("--upstream-root must point to the pinned SAM-TTA repository")
    try:
        revision = _verify_upstream(upstream_root)
        config_path = _resolve_upstream_config(upstream_root, args.cfg)
    except ValueError as exc:
        parser.error(str(exc))
    args.manifest = args.manifest.resolve()
    args.image_root = args.image_root.resolve()
    args.output = args.output.resolve()
    if args.checkpoint_dir is not None:
        args.checkpoint_dir = args.checkpoint_dir.resolve()
    gpu_ids = [item.strip() for item in args.gpu_ids.split(",")]
    if len(gpu_ids) != 1 or not gpu_ids[0].isdigit():
        parser.error("this smoke test is single-device only; provide one numeric GPU ID")
    if args.max_cases < 1:
        parser.error("--max-cases must be positive")
    sys.dont_write_bytecode = True
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.chdir(upstream_root)
    os.environ["CUDA_VISIBLE_DEVICES"] = gpu_ids[0]
    sys.path.insert(0, str(upstream_root))

    from samtta_reliability import load_unlabeled_manifest

    try:
        prompt_kind = _single_prompt_kind(load_unlabeled_manifest(args.manifest))
    except ValueError as exc:
        parser.error(str(exc))

    import lightning as L
    import torch
    import torch.optim as optim
    from lightning.fabric.loggers import TensorBoardLogger

    from datasets.tools import ResizeAndPad
    from losses import DiceLoss, kl_spatial_per_channel
    from methods.adaptation_samtta import configure_opt, load_config
    from model import Model
    from sam_lora import LoRA_Sam
    from utils.nonlinear import LearnableBezierTransform
    from utils.tools import copy_model, momentum_update

    from samtta_reliability import (
        StateStore,
        TrackBManifestDataset,
        capture_state,
        build_samtta_state_registry,
        run_pinned_samtta_case,
    )
    from samtta_reliability.decision import UpdateDecision, decide_update

    cfg_args = argparse.Namespace(
        dataset=args.dataset,
        prompt=prompt_kind,
        gpu_ids=gpu_ids[0],
    )
    cfg = load_config(config_path, cfg_args)
    cfg.out_dir = str(args.output)
    if args.checkpoint_dir is not None:
        cfg.model.checkpoint = str(args.checkpoint_dir)
    checkpoint = Path(Model(cfg).get_checkpoint(cfg.model.type))
    if not checkpoint.is_file():
        parser.error("configured SAM checkpoint is missing")
    checkpoint_hash = _file_sha256(checkpoint)
    if args.checkpoint_sha256 and checkpoint_hash != args.checkpoint_sha256.lower():
        parser.error("checkpoint SHA-256 mismatch")
    if not torch.cuda.is_available():
        parser.error("CUDA GPU is required for this meeting smoke run")
    try:
        selected_dir, pre_dir, candidate_dir, results_path = _prepare_output_artifacts(
            args.output, overwrite=args.overwrite
        )
    except (FileExistsError, NotADirectoryError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "event": "smoke_start", "upstream_revision": revision,
        "checkpoint_sha256": checkpoint_hash, "config": config_path,
        "decision_mode": "forced_" + args.decision,
        "torch": torch.__version__, "lightning": L.__version__,
    }, sort_keys=True), flush=True)

    fabric = L.Fabric(
        accelerator="auto",
        devices=1,
        strategy="auto",
        loggers=[TensorBoardLogger(str(args.output), name="track-b-smoke")],
    )
    fabric.launch()
    fabric.seed_everything(1337 + fabric.global_rank)

    with fabric.device:
        model = Model(cfg)
        model.setup_pm()
        LoRA_Sam(model.model, 4)
        anchor_model = copy_model(model)

    optimizer, scheduler = configure_opt(cfg, model.model)
    model, optimizer = fabric.setup(model, optimizer)
    transform_auto = LearnableBezierTransform().to(fabric.device)
    optimizer_auto = optim.Adam(transform_auto.parameters(), lr=0.1)
    counters = StateStore(w_max=0.0, stream_step=0)
    state_registry = build_samtta_state_registry(
        student=model,
        anchor=anchor_model,
        sbct=transform_auto,
        optimizer=optimizer,
        sbct_optimizer=optimizer_auto,
        scheduler=scheduler,
        counters=counters,
    )

    target_size = model.model.image_encoder.img_size
    resize_and_pad = ResizeAndPad(target_size)
    dataset = TrackBManifestDataset(
        args.manifest,
        args.image_root,
        image_loader=_read_rgb,
        image_transform=resize_and_pad.transform_image,
        target_size=target_size,
    )

    dice_loss = DiceLoss()
    for index in range(min(len(dataset), args.max_cases)):
        case = dataset[index]
        prompt = case.to_sam_prompt(device=fabric.device)

        if args.decision == "accept":
            decide = lambda _: decide_update(
                use_evidence_gate=False,
                use_benefit_gate=False,
            )
        else:
            decide = lambda _: UpdateDecision(
                accepted=False,
                reason="smoke_forced_rejection",
                evidence_passed=None,
                benefit_passed=None,
            )

        started = time.perf_counter()
        step_before = counters.get("stream_step")
        before = capture_state(state_registry) if args.decision == "reject" else None
        before_digest = after_digest = None
        outcome = run_pinned_samtta_case(
            case.image,
            prompt,
            state_registry=state_registry,
            fabric=fabric,
            dice_loss=dice_loss,
            feature_alignment_loss=kl_spatial_per_channel,
            momentum_update=momentum_update,
            decide_features=decide,
        )
        if before is not None:
            after = capture_state(state_registry)
            before_digest = _snapshot_digest(before)
            after_digest = _snapshot_digest(
                after,
                stream_step_override=before.component_states["counters"]["stream_step"],
            )
            if before_digest != after_digest:
                raise RuntimeError("real-model rollback state mismatch")

        expected_prediction = (
            outcome.candidate_prediction if args.decision == "accept"
            else outcome.pre_update_prediction
        )
        if (
            counters.get("stream_step") != step_before + 1
            or outcome.decision.accepted != (args.decision == "accept")
            or outcome.rolled_back != (args.decision == "reject")
            or not torch.equal(outcome.prediction, expected_prediction)
        ):
            raise RuntimeError("forced decision or selected prediction mismatch")

        safe_id = re.sub(r"[^A-Za-z0-9_.-]+", "_", case.case_id)
        safe_id = f"{safe_id}_{hashlib.sha256(case.case_id.encode()).hexdigest()[:8]}"
        _save_mask(selected_dir / f"{safe_id}.png", outcome.prediction)
        _save_mask(pre_dir / f"{safe_id}.png", outcome.pre_update_prediction)
        _save_mask(candidate_dir / f"{safe_id}.png", outcome.candidate_prediction)

        record = {
            "case_id": case.case_id,
            "group_id": case.group_id,
            "image_size": {"width": case.image_size[0], "height": case.image_size[1]},
            "prompt_kind": case.prompt_kind,
            "prompt_source": case.prompt_source,
            "decision": outcome.decision.reason,
            "accepted": outcome.decision.accepted,
            "rolled_back": outcome.rolled_back,
            "stream_step": counters.get("stream_step"),
            "features": outcome.features,
            "decision_mode": "forced_" + args.decision,
            "rollback_state_match": before_digest == after_digest if before is not None else None,
            "before_state_sha256": before_digest,
            "after_state_sha256": after_digest,
            "selected_prediction_match": True,
            "elapsed_seconds": round(time.perf_counter() - started, 3),
            "upstream_revision": revision,
            "checkpoint_sha256": checkpoint_hash,
        }
        with results_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

        fabric.print(json.dumps({
            "event": "smoke_case", "case_id": case.case_id,
            "accepted": record["accepted"], "rolled_back": record["rolled_back"],
            "state_match": record["rollback_state_match"],
            "selected_match": record["selected_prediction_match"],
            "stream_step": record["stream_step"],
            "elapsed_seconds": record["elapsed_seconds"],
        }, sort_keys=True))

    fabric.print(f"Track B smoke test complete: {min(len(dataset), args.max_cases)} cases")


if __name__ == "__main__":
    main()
