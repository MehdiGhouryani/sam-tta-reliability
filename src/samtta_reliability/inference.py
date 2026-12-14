"""Mask-blind input contract for prompt-independent test-time inference."""

from __future__ import annotations

from dataclasses import dataclass
import re
import math
from typing import Any, Mapping


_FORBIDDEN_KEYS = {
    "mask", "masks", "gt", "gtmask", "gtmasks", "gt_mask", "gt_masks",
    "groundtruth", "ground_truth", "label", "labels", "label_path",
    "mask_path", "bbox_gt", "gt_bbox", "point_gt", "gt_point",
    "target_mask", "targetmask", "annotation", "annotations", "ground_truth_path", "gt_path",
}


def _normalise_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def _find_forbidden_keys(value: Any, prefix: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalised = _normalise_key(key)
            path = f"{prefix}.{key}" if prefix else str(key)
            forbidden_exact = {_normalise_key(item) for item in _FORBIDDEN_KEYS}
            forbidden_token = any(
                token in normalised
                for token in ("mask", "label", "groundtruth", "annotation")
            )
            gt_prompt_key = normalised.startswith("gt") and any(
                token in normalised for token in ("bbox", "box", "point")
            )
            if normalised in forbidden_exact or forbidden_token or gt_prompt_key:
                found.append(path)
            found.extend(_find_forbidden_keys(child, path))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            found.extend(_find_forbidden_keys(child, f"{prefix}[{index}]"))
    return found


def validate_unlabeled_features(features: Mapping[str, Any]) -> dict[str, float]:
    """Validate a flat scalar feature vector without test-label provenance."""
    if not isinstance(features, Mapping) or not features:
        raise ValueError("unlabeled feature vector must be a non-empty mapping")
    validated: dict[str, float] = {}
    forbidden_exact = {
        "gt", "gtmask", "gtmasks", "mask", "masks", "label", "labels",
        "maskpath", "labelpath", "groundtruth", "groundtruthmask",
        "annotation", "annotations",
    }
    for key, value in features.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("feature names must be non-empty strings")
        normalised = _normalise_key(key)
        forbidden = (
            normalised in forbidden_exact
            or any(token in normalised for token in ("groundtruth", "annotation", "label"))
            or (
                normalised.startswith("gt")
                and any(token in normalised for token in ("mask", "bbox", "box", "point"))
            )
        )
        if forbidden:
            raise ValueError(f"unlabeled feature vector contains forbidden field: {key}")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"feature {key!r} must be a numeric scalar")
        numeric = float(value)
        if not math.isfinite(numeric):
            raise ValueError(f"feature {key!r} must be finite")
        validated[key] = numeric
    return validated


@dataclass(frozen=True)
class PromptSpec:
    kind: str
    coordinates: tuple[float, ...]
    source: str
    derived_from_test_gt: bool = False

    def validate(self) -> None:
        if self.kind not in {"box", "point"}:
            raise ValueError("prompt kind must be 'box' or 'point'")
        expected = 4 if self.kind == "box" else 2
        if len(self.coordinates) != expected:
            raise ValueError(f"{self.kind} prompt requires {expected} coordinates")
        if any(not math.isfinite(value) for value in self.coordinates):
            raise ValueError("prompt coordinates must be finite")
        if not self.source.strip():
            raise ValueError("prompt source must be recorded")
        source_key = _normalise_key(self.source)
        if self.derived_from_test_gt or any(
            token in source_key
            for token in ("oracle", "groundtruth", "gtmask", "gtbox", "gtpoint", "gtderived", "maskderived")
        ):
            raise ValueError("Track B prompt must not be derived from test Ground Truth")


@dataclass(frozen=True)
class UnlabeledCase:
    case_id: str
    image: Any
    prompt: PromptSpec
    group_id: str


def validate_unlabeled_record(record: Mapping[str, Any]) -> UnlabeledCase:
    """Build a Track B case and reject any GT / label fields in the record."""
    forbidden = _find_forbidden_keys(record)
    if forbidden:
        raise ValueError(f"mask-blind inference record contains forbidden fields: {forbidden}")
    for key in ("case_id", "image", "prompt"):
        if key not in record:
            raise ValueError(f"missing required inference field: {key}")
    prompt = record["prompt"]
    if not isinstance(prompt, PromptSpec):
        raise TypeError("prompt must be a PromptSpec with recorded provenance")
    prompt.validate()
    case_id = str(record["case_id"]).strip()
    if not case_id:
        raise ValueError("case_id must not be empty")
    if "group_id" not in record or not str(record["group_id"]).strip():
        raise ValueError("group_id is required for group-disjoint evaluation")
    group_id = record["group_id"]
    return UnlabeledCase(
        case_id=case_id,
        image=record["image"],
        prompt=prompt,
        group_id=str(group_id),
    )
