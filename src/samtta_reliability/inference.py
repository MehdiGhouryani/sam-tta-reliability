"""Mask-blind input contract for prompt-independent test-time inference."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping


_FORBIDDEN_KEYS = {
    "mask", "masks", "gt", "gtmask", "gtmasks", "gt_mask", "gt_masks",
    "groundtruth", "ground_truth", "label", "labels", "label_path",
    "mask_path", "bbox_gt", "gt_bbox", "point_gt", "gt_point",
}


def _normalise_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def _find_forbidden_keys(value: Any, prefix: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalised = _normalise_key(key)
            path = f"{prefix}.{key}" if prefix else str(key)
            if normalised in {_normalise_key(item) for item in _FORBIDDEN_KEYS}:
                found.append(path)
            found.extend(_find_forbidden_keys(child, path))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            found.extend(_find_forbidden_keys(child, f"{prefix}[{index}]"))
    return found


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
        if not self.source.strip():
            raise ValueError("prompt source must be recorded")
        if self.derived_from_test_gt:
            raise ValueError("Track B prompt must not be derived from test Ground Truth")


@dataclass(frozen=True)
class UnlabeledCase:
    case_id: str
    image: Any
    prompt: PromptSpec
    group_id: str | None = None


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
    group_id = record.get("group_id")
    if group_id is not None and not str(group_id).strip():
        raise ValueError("group_id must be non-empty when supplied")
    return UnlabeledCase(
        case_id=case_id,
        image=record["image"],
        prompt=prompt,
        group_id=None if group_id is None else str(group_id),
    )
