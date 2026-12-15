"""Prediction-fragmentation signals for source/adapted binary masks.

This is a transparent 2-D reference implementation. Connectivity and the
minimum component area must be recorded because exact reproduction of a
published implementation requires matching those conventions.
"""
from __future__ import annotations

import math
from collections import deque
from numbers import Real
from typing import Any


def _rows(mask: Any, name: str) -> list[list[bool]]:
    """Convert a 2-D nested sequence / NumPy array / torch tensor to booleans."""
    if hasattr(mask, "detach"):
        mask = mask.detach().cpu()
    if hasattr(mask, "tolist"):
        mask = mask.tolist()
    if not isinstance(mask, (list, tuple)) or not mask:
        raise ValueError(f"{name} must be a non-empty 2-D mask")
    if not all(isinstance(row, (list, tuple)) for row in mask):
        raise ValueError(f"{name} must be 2-D; squeeze singleton dimensions first")
    width = len(mask[0])
    if width == 0 or any(len(row) != width for row in mask):
        raise ValueError(f"{name} must be rectangular and non-empty")
    binary_rows = []
    for row in mask:
        binary_row = []
        for value in row:
            if isinstance(value, bool):
                binary_row.append(value)
            elif isinstance(value, Real) and float(value) in (0.0, 1.0):
                binary_row.append(bool(value))
            else:
                raise ValueError(f"{name} must contain only binary 0/1 values; threshold probabilities first")
        binary_rows.append(binary_row)
    return binary_rows


def _disagreement(
    source: list[list[bool]], adapted: list[list[bool]]
) -> list[list[bool]]:
    if len(source) != len(adapted) or len(source[0]) != len(adapted[0]):
        raise ValueError("source_mask and adapted_mask must have identical shapes")
    return [
        [a != b for a, b in zip(source_row, adapted_row)]
        for source_row, adapted_row in zip(source, adapted)
    ]


def _component_regions(
    mask: list[list[bool]], connectivity: int
) -> list[list[tuple[int, int]]]:
    height, width = len(mask), len(mask[0])
    visited = [bytearray(width) for _ in range(height)]
    if connectivity == 4:
        neighbors = ((-1, 0), (1, 0), (0, -1), (0, 1))
    elif connectivity == 8:
        neighbors = (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        )
    else:
        raise ValueError("connectivity must be 4 or 8")

    regions: list[list[tuple[int, int]]] = []
    for y in range(height):
        for x in range(width):
            if not mask[y][x] or visited[y][x]:
                continue
            visited[y][x] = 1
            queue = deque([(y, x)])
            region: list[tuple[int, int]] = []
            while queue:
                cy, cx = queue.popleft()
                region.append((cy, cx))
                for dy, dx in neighbors:
                    ny, nx = cy + dy, cx + dx
                    if (
                        0 <= ny < height
                        and 0 <= nx < width
                        and mask[ny][nx]
                        and not visited[ny][nx]
                    ):
                        visited[ny][nx] = 1
                        queue.append((ny, nx))
            regions.append(region)
    return regions


def _component_areas(mask: list[list[bool]], connectivity: int) -> list[int]:
    return [len(region) for region in _component_regions(mask, connectivity)]


def _numeric_rows(mask: Any, name: str) -> list[list[float]]:
    """Convert a 2-D probability map without binarizing its values."""
    if hasattr(mask, "detach"):
        mask = mask.detach().cpu()
    if hasattr(mask, "tolist"):
        mask = mask.tolist()
    if not isinstance(mask, (list, tuple)) or not mask:
        raise ValueError(f"{name} must be a non-empty 2-D map")
    if not all(isinstance(row, (list, tuple)) for row in mask):
        raise ValueError(f"{name} must be 2-D; squeeze singleton dimensions first")
    width = len(mask[0])
    if width == 0 or any(len(row) != width for row in mask):
        raise ValueError(f"{name} must be rectangular and non-empty")
    try:
        return [[float(value) for value in row] for row in mask]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must contain numeric values") from exc


def _entropy_mean(
    probabilities: Any,
    disagreement: list[list[bool]],
    eps: float,
) -> float | None:
    if probabilities is None:
        return None
    probs = _numeric_rows(probabilities, "probabilities")
    if len(probs) != len(disagreement) or len(probs[0]) != len(disagreement[0]):
        raise ValueError("probabilities must have the same 2-D shape as the masks")

    values = []
    for y, row in enumerate(disagreement):
        for x, is_disagreement in enumerate(row):
            if not is_disagreement:
                continue
            raw = probabilities[y][x]
            try:
                p = float(raw)
            except (TypeError, ValueError) as exc:
                raise ValueError("probabilities must contain numeric foreground probabilities") from exc
            if not math.isfinite(p) or p < 0.0 or p > 1.0:
                raise ValueError("foreground probabilities must be finite and in [0, 1]")
            p = min(max(p, eps), 1.0 - eps)
            values.append(-(p * math.log(p) + (1.0 - p) * math.log(1.0 - p)))
    return (sum(values) / len(values)) if values else None


def fragmentation_features(
    source_mask: Any,
    adapted_mask: Any,
    *,
    probabilities: Any = None,
    previous_adapted_mask: Any = None,
    min_component_area: int = 16,
    connectivity: int = 4,
    entropy_eps: float = 1e-7,
) -> dict[str, float | int | None]:
    """Compute disagreement geometry between source and adapted 2-D masks.

    Args:
        source_mask: Frozen source-model binary mask.
        adapted_mask: Candidate adapted binary mask.
        probabilities: Optional foreground-probability map from the adapted
            model. Mean binary entropy is measured only on disagreement pixels.
        previous_adapted_mask: Previous trajectory mask for delta-n and
            delta-disagreement features. Omit for the first adaptation step.
        min_component_area: Components smaller than this are excluded from
            the filtered component count, but included in the raw count.
        connectivity: Explicit 4- or 8-neighbour connectivity.
        entropy_eps: Clamp used for numerically stable binary entropy.

    Notes:
        The output is a signal family, not a harm label. It uses no ground
        truth. The exact connectivity / entropy convention must be matched
        against a reference implementation before claiming paper-level parity.
    """
    if type(min_component_area) is not int or min_component_area < 1:
        raise ValueError("min_component_area must be a positive integer")
    if not (0.0 < entropy_eps < 0.5):
        raise ValueError("entropy_eps must be between 0 and 0.5")

    source = _rows(source_mask, "source_mask")
    adapted = _rows(adapted_mask, "adapted_mask")
    disagreement = _disagreement(source, adapted)
    height, width = len(disagreement), len(disagreement[0])
    total_pixels = height * width
    changed_pixels = sum(sum(row) for row in disagreement)
    areas = _component_areas(disagreement, connectivity)
    retained = [area for area in areas if area >= min_component_area]

    result: dict[str, float | int | None] = {
        "height": height,
        "width": width,
        "n_pixels": total_pixels,
        "n_disagreement_pixels": changed_pixels,
        "disagreement_ratio": changed_pixels / total_pixels,
        "n_components_raw": len(areas),
        "n_components": len(retained),
        "n_components_filtered_out": len(areas) - len(retained),
        "component_area_mean": (sum(retained) / len(retained)) if retained else 0.0,
        "component_area_max": max(retained) if retained else 0,
        "component_area_total": sum(retained),
        "mean_binary_entropy_on_disagreement": _entropy_mean(
            probabilities, disagreement, entropy_eps
        ),
        "connectivity": connectivity,
        "min_component_area": min_component_area,
    }

    if previous_adapted_mask is not None:
        previous = _rows(previous_adapted_mask, "previous_adapted_mask")
        previous_disagreement = _disagreement(source, previous)
        previous_changed = sum(sum(row) for row in previous_disagreement)
        previous_areas = _component_areas(previous_disagreement, connectivity)
        previous_retained = sum(area >= min_component_area for area in previous_areas)
        result["previous_disagreement_ratio"] = previous_changed / total_pixels
        result["delta_disagreement_ratio"] = (
            changed_pixels - previous_changed
        ) / total_pixels
        result["previous_n_components"] = previous_retained
        result["delta_n_components"] = len(retained) - previous_retained
    else:
        result["previous_disagreement_ratio"] = None
        result["delta_disagreement_ratio"] = None
        result["previous_n_components"] = None
        result["delta_n_components"] = None

    return result



def harmful_accepted_area(
    source_mask: Any,
    adapted_mask: Any,
    ground_truth: Any,
    *,
    min_component_area: int = 16,
    connectivity: int = 4,
) -> dict[str, float | int]:
    """Offline HA metric; requires ground truth and must never be used online.

    For each disagreement component R of at least min_component_area, compare
    the source and adapted foreground/background error rates against GT.
    A component is harmful when the adapted error rate is strictly larger.
    The numerator sums harmful retained-component area; the denominator is
    the full disagreement area, including components below the size threshold.
    """
    if type(min_component_area) is not int or min_component_area < 1:
        raise ValueError("min_component_area must be a positive integer")
    source = _rows(source_mask, "source_mask")
    adapted = _rows(adapted_mask, "adapted_mask")
    gt = _rows(ground_truth, "ground_truth")
    disagreement = _disagreement(source, adapted)
    if len(gt) != len(source) or len(gt[0]) != len(source[0]):
        raise ValueError("ground_truth must have the same 2-D shape as the masks")

    disagreement_area = sum(sum(row) for row in disagreement)
    regions = _component_regions(disagreement, connectivity)
    harmful_area = 0
    scored_components = 0
    harmful_components = 0
    for region in regions:
        area = len(region)
        if area < min_component_area:
            continue
        scored_components += 1
        source_errors = sum(source[y][x] != gt[y][x] for y, x in region)
        adapted_errors = sum(adapted[y][x] != gt[y][x] for y, x in region)
        if adapted_errors > source_errors:
            harmful_area += area
            harmful_components += 1

    ha = (harmful_area / disagreement_area) if disagreement_area else 0.0
    return {
        "ha": ha,
        "disagreement_area": disagreement_area,
        "harmful_area": harmful_area,
        "n_components_raw": len(regions),
        "n_components_scored": scored_components,
        "n_components_ignored": len(regions) - scored_components,
        "n_harmful_components": harmful_components,
        "min_component_area": min_component_area,
        "connectivity": connectivity,
    }
