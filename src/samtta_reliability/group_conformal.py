"""Group-level split-conformal intervals for clustered segmentation cases."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Hashable, Iterable


@dataclass(frozen=True)
class GroupConformalCalibrator:
    alpha: float
    radius: float
    n_groups: int
    group_scores: tuple[tuple[Hashable, float], ...]

    def interval(self, prediction: float) -> tuple[float, float]:
        if not math.isfinite(prediction):
            raise ValueError("prediction must be finite")
        return prediction - self.radius, prediction + self.radius


def fit_group_conformal(
    targets: Iterable[float],
    predictions: Iterable[float],
    group_ids: Iterable[Hashable],
    *,
    alpha: float = 0.1,
) -> GroupConformalCalibrator:
    """Calibrate a simultaneous group-level absolute-residual interval.

    Each group's score is its maximum absolute residual. The finite-sample
    quantile is computed over independent groups, not individual images.
    """
    if not math.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must be finite and strictly between 0 and 1")

    ys = list(targets)
    ps = list(predictions)
    gs = list(group_ids)
    if not ys or len(ys) != len(ps) or len(ys) != len(gs):
        raise ValueError("targets, predictions, and group_ids must have equal non-zero length")

    scores: dict[Hashable, float] = {}
    for y, p, group in zip(ys, ps, gs):
        if group is None or group == "":
            raise ValueError("group_ids must not contain empty values")
        if not math.isfinite(y) or not math.isfinite(p):
            raise ValueError("targets and predictions must be finite")
        residual = abs(y - p)
        scores[group] = max(scores.get(group, 0.0), residual)

    ordered = sorted(scores.items(), key=lambda item: str(item[0]))
    values = sorted(score for _, score in ordered)
    n_groups = len(values)
    rank = math.ceil((n_groups + 1) * (1.0 - alpha))
    radius = math.inf if rank > n_groups else values[rank - 1]

    return GroupConformalCalibrator(
        alpha=alpha,
        radius=radius,
        n_groups=n_groups,
        group_scores=tuple(ordered),
    )
