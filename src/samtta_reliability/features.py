"""Build mask-blind scalar features from pre-update and candidate predictions."""

from __future__ import annotations

import math
from typing import Any

from .fragmentation import fragmentation_features
from .inference import validate_unlabeled_features


def _validate_iou(value: float | None, name: str) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a numeric scalar")
    value = float(value)
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be finite and in [0, 1]")
    return value


def build_prediction_features(
    pre_update_mask: Any,
    candidate_mask: Any,
    *,
    pre_update_iou: float | None = None,
    candidate_iou: float | None = None,
    candidate_probabilities: Any = None,
    previous_candidate_mask: Any = None,
    min_component_area: int = 16,
    connectivity: int = 4,
) -> dict[str, float]:
    """Extract scalar features using predictions only; no GT argument exists."""
    before_iou = _validate_iou(pre_update_iou, "pre_update_iou")
    after_iou = _validate_iou(candidate_iou, "candidate_iou")
    raw = fragmentation_features(
        pre_update_mask,
        candidate_mask,
        probabilities=candidate_probabilities,
        previous_adapted_mask=previous_candidate_mask,
        min_component_area=min_component_area,
        connectivity=connectivity,
    )

    selected = (
        "disagreement_ratio",
        "n_components_raw",
        "n_components",
        "n_components_filtered_out",
        "component_area_mean",
        "component_area_max",
        "component_area_total",
        "mean_binary_entropy_on_disagreement",
        "previous_disagreement_ratio",
        "delta_disagreement_ratio",
        "previous_n_components",
        "delta_n_components",
    )
    features = {
        key: float(raw[key])
        for key in selected
        if raw.get(key) is not None
    }
    if before_iou is not None:
        features["pre_update_predicted_iou"] = before_iou
    if after_iou is not None:
        features["candidate_predicted_iou"] = after_iou
    if before_iou is not None and after_iou is not None:
        features["predicted_iou_delta"] = after_iou - before_iou

    return validate_unlabeled_features(features)
