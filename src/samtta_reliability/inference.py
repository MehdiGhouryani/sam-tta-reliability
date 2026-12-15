"""Mask-blind input contract for prompt-independent test-time inference."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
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
            or any(
                token in normalised
                for token in ("groundtruth", "annotation", "label", "oracle", "target")
            )
            or normalised.startswith("gt")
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
    coordinate_space: str = "original_image_pixels"

    def validate(self) -> None:
        if not isinstance(self.kind, str):
            raise TypeError("prompt kind must be a string")
        if not isinstance(self.source, str):
            raise TypeError("prompt source must be a string")
        if self.kind not in {"box", "point"}:
            raise ValueError("prompt kind must be 'box' or 'point'")
        if self.coordinate_space != "original_image_pixels":
            raise ValueError("manifest prompts must use original_image_pixels coordinates")
        expected = 4 if self.kind == "box" else 2
        if len(self.coordinates) != expected:
            raise ValueError(f"{self.kind} prompt requires {expected} coordinates")
        if any(
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
            for value in self.coordinates
        ):
            raise ValueError("prompt coordinates must be finite numeric values")
        if any(value < 0 for value in self.coordinates):
            raise ValueError("prompt coordinates must be non-negative")
        if self.kind == "box" and (
            self.coordinates[0] >= self.coordinates[2]
            or self.coordinates[1] >= self.coordinates[3]
        ):
            raise ValueError("box coordinates must satisfy x1 < x2 and y1 < y2")
        if not self.source.strip():
            raise ValueError("prompt source must be recorded")
        source_key = _normalise_key(self.source)
        if self.derived_from_test_gt or any(
            token in source_key
            for token in ("oracle", "groundtruth", "gt", "gtderived", "maskderived", "target", "annotation", "label")
        ):
            raise ValueError("Track B prompt must not be derived from test Ground Truth")


def load_unlabeled_manifest(path: str | Path) -> list["UnlabeledCase"]:
    """Load a strict JSONL Track B manifest with no mask or label fields."""
    entries: list[UnlabeledCase] = []
    seen_ids: set[str] = set()
    allowed_fields = {"case_id", "image_path", "image_size", "group_id", "prompt"}
    prompt_fields = {"kind", "coordinates", "source", "coordinate_space"}

    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSON on line {line_number}") from exc
            if not isinstance(record, Mapping):
                raise TypeError(f"manifest line {line_number} must contain a JSON object")
            forbidden = _find_forbidden_keys(record)
            if forbidden:
                raise ValueError(
                    f"manifest line {line_number} contains forbidden fields: {forbidden}"
                )
            extra = set(record) - allowed_fields
            missing = allowed_fields - set(record)
            if extra or missing:
                raise ValueError(
                    f"manifest line {line_number} fields differ: "
                    f"missing={sorted(missing)}, extra={sorted(extra)}"
                )
            prompt_data = record["prompt"]
            if not isinstance(prompt_data, Mapping):
                raise TypeError(f"manifest line {line_number} prompt must be an object")
            prompt_extra = set(prompt_data) - prompt_fields
            prompt_missing = prompt_fields - set(prompt_data)
            if prompt_extra or prompt_missing:
                raise ValueError(
                    f"manifest line {line_number} prompt fields differ: "
                    f"missing={sorted(prompt_missing)}, extra={sorted(prompt_extra)}"
                )
            if not isinstance(record["image_path"], str) or not record["image_path"].strip():
                raise ValueError(f"manifest line {line_number} image_path must be non-empty")
            relative_path = PurePosixPath(record["image_path"])
            windows_path = PureWindowsPath(record["image_path"])
            if (
                relative_path.is_absolute()
                or windows_path.is_absolute()
                or windows_path.drive
                or ".." in relative_path.parts
                or "\\" in record["image_path"]
            ):
                raise ValueError(f"manifest line {line_number} image_path must be a safe relative POSIX path")
            image_size = record["image_size"]
            if not isinstance(image_size, Mapping) or set(image_size) != {"width", "height"}:
                raise ValueError(f"manifest line {line_number} image_size must contain width and height")
            if any(
                isinstance(image_size[key], bool)
                or not isinstance(image_size[key], int)
                or image_size[key] <= 0
                for key in ("width", "height")
            ):
                raise ValueError(f"manifest line {line_number} image_size values must be positive integers")
            coordinates = prompt_data["coordinates"]
            if not isinstance(coordinates, list):
                raise TypeError(f"manifest line {line_number} prompt coordinates must be a list")
            if any(
                isinstance(value, bool) or not isinstance(value, (int, float))
                for value in coordinates
            ):
                raise TypeError(f"manifest line {line_number} coordinates must be numeric")
            try:
                prompt = PromptSpec(
                    kind=prompt_data["kind"],
                    coordinates=tuple(float(value) for value in coordinates),
                    source=prompt_data["source"],
                    coordinate_space=prompt_data["coordinate_space"],
                )
                case = validate_unlabeled_record({
                    "case_id": record["case_id"],
                    "image": record["image_path"],
                    "image_size": image_size,
                    "group_id": record["group_id"],
                    "prompt": prompt,
                })
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid manifest line {line_number}: {exc}") from exc
            if case.case_id in seen_ids:
                raise ValueError(f"duplicate case_id on line {line_number}: {case.case_id}")
            seen_ids.add(case.case_id)
            entries.append(case)

    if not entries:
        raise ValueError("Track B manifest contains no cases")
    return entries


@dataclass(frozen=True)
class UnlabeledCase:
    case_id: str
    image: Any
    prompt: PromptSpec
    group_id: str
    image_size: tuple[int, int] | None = None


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
    if not isinstance(record["case_id"], str) or not record["case_id"].strip():
        raise ValueError("case_id must be a non-empty string")
    case_id = record["case_id"].strip()
    if record["image"] is None:
        raise ValueError("image is required")
    if "group_id" not in record or not isinstance(record["group_id"], str) or not record["group_id"].strip():
        raise ValueError("group_id is required as a non-empty string for group-disjoint evaluation")
    group_id = record["group_id"]
    image_size = None
    if "image_size" in record:
        size = record["image_size"]
        if not isinstance(size, Mapping) or set(size) != {"width", "height"}:
            raise ValueError("image_size must contain width and height")
        width, height = size["width"], size["height"]
        if any(
            isinstance(value, bool) or not isinstance(value, int) or value <= 0
            for value in (width, height)
        ):
            raise ValueError("image_size values must be positive integers")
        coords = prompt.coordinates
        if prompt.kind == "box" and (coords[2] > width or coords[3] > height):
            raise ValueError("box prompt coordinates exceed original image bounds")
        if prompt.kind == "point" and (coords[0] >= width or coords[1] >= height):
            raise ValueError("point prompt coordinates exceed original image bounds")
        image_size = (width, height)
    return UnlabeledCase(
        case_id=case_id,
        image=record["image"],
        prompt=prompt,
        group_id=str(group_id),
        image_size=image_size,
    )
