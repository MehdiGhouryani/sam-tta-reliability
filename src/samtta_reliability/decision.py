"""Leakage-safe accept/reject policy for a candidate SAM-TTA update."""

from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class EvidenceObservation:
    knn_distance: float
    uncertainty: float
    prompt_instability: float


@dataclass(frozen=True)
class EvidenceLimits:
    max_knn_distance: float
    max_uncertainty: float
    max_prompt_instability: float


@dataclass(frozen=True)
class BenefitBounds:
    delta_dice_lower: float
    delta_hd95_upper: float


@dataclass(frozen=True)
class BenefitPolicy:
    min_delta_dice: float = 0.0
    max_delta_hd95: float = 0.0


@dataclass(frozen=True)
class UpdateDecision:
    accepted: bool
    reason: str
    evidence_passed: bool | None
    benefit_passed: bool | None


def _finite_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a numeric scalar")
    if not math.isfinite(float(value)):
        raise ValueError(f"{name} must be finite")


def _finite_nonnegative(name: str, value: float) -> None:
    _finite_number(name, value)
    if value < 0:
        raise ValueError(f"{name} must be finite and non-negative")


def evidence_sufficient(
    observation: EvidenceObservation,
    limits: EvidenceLimits,
) -> bool:
    """Apply fixed support limits; thresholds must be calibrated elsewhere."""
    values = {
        "knn_distance": observation.knn_distance,
        "uncertainty": observation.uncertainty,
        "prompt_instability": observation.prompt_instability,
        "max_knn_distance": limits.max_knn_distance,
        "max_uncertainty": limits.max_uncertainty,
        "max_prompt_instability": limits.max_prompt_instability,
    }
    for name, value in values.items():
        _finite_nonnegative(name, value)
    return (
        observation.knn_distance <= limits.max_knn_distance
        and observation.uncertainty <= limits.max_uncertainty
        and observation.prompt_instability <= limits.max_prompt_instability
    )


def decide_update(
    *,
    evidence: EvidenceObservation | None = None,
    evidence_limits: EvidenceLimits | None = None,
    benefit_bounds: BenefitBounds | None = None,
    benefit_policy: BenefitPolicy = BenefitPolicy(),
    use_evidence_gate: bool = True,
    use_benefit_gate: bool = True,
) -> UpdateDecision:
    """Decide whether a temporary candidate state may be committed.

    Disable both gates to represent standard SAM-TTA (always commit).
    The source-SAM arm does not create a candidate update and is handled
    outside this function.
    """
    if not isinstance(benefit_policy, BenefitPolicy):
        raise TypeError("benefit_policy must be a BenefitPolicy")
    if type(use_evidence_gate) is not bool or type(use_benefit_gate) is not bool:
        raise TypeError("gate switches must be booleans")
    _finite_number("min_delta_dice", benefit_policy.min_delta_dice)
    _finite_number("max_delta_hd95", benefit_policy.max_delta_hd95)

    evidence_passed: bool | None = None
    benefit_passed: bool | None = None

    if use_evidence_gate:
        if evidence is None or evidence_limits is None:
            raise ValueError("evidence and evidence_limits are required when the evidence gate is enabled")
        evidence_passed = evidence_sufficient(evidence, evidence_limits)
        if not evidence_passed:
            return UpdateDecision(False, "evidence_insufficient", False, None)

    if use_benefit_gate:
        if benefit_bounds is None:
            raise ValueError("benefit_bounds are required when the benefit gate is enabled")
        if not isinstance(benefit_bounds, BenefitBounds):
            raise TypeError("benefit_bounds must be BenefitBounds")
        _finite_number("delta_dice_lower", benefit_bounds.delta_dice_lower)
        _finite_number("delta_hd95_upper", benefit_bounds.delta_hd95_upper)
        benefit_passed = (
            benefit_bounds.delta_dice_lower > benefit_policy.min_delta_dice
            and benefit_bounds.delta_hd95_upper <= benefit_policy.max_delta_hd95
        )
        if not benefit_passed:
            return UpdateDecision(False, "benefit_not_certified", evidence_passed, False)

    return UpdateDecision(True, "accepted", evidence_passed, benefit_passed)
