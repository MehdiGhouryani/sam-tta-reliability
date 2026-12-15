"""Prediction selection around transactional test-time adaptation."""

from __future__ import annotations

from dataclasses import dataclass
import copy
from typing import Any, Callable, Mapping

from .inference import validate_unlabeled_features
from .transaction import TrialOutcome, run_trial


def _clone_prediction(value: Any) -> Any:
    if callable(getattr(value, "detach", None)) and callable(getattr(value, "clone", None)):
        return value.detach().clone()
    if isinstance(value, dict):
        return {key: _clone_prediction(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_clone_prediction(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_clone_prediction(item) for item in value)
    return copy.deepcopy(value)


@dataclass(frozen=True)
class CandidateEvaluation:
    """Retain pre-update and candidate outputs plus unlabeled decision features."""

    pre_update_prediction: Any
    candidate_prediction: Any
    features: Mapping[str, Any]

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "pre_update_prediction", _clone_prediction(self.pre_update_prediction)
        )
        object.__setattr__(
            self, "candidate_prediction", _clone_prediction(self.candidate_prediction)
        )


@dataclass(frozen=True)
class PredictionOutcome:
    """Selected output plus candidate evidence for isolated offline evaluation."""

    prediction: Any
    pre_update_prediction: Any
    candidate_prediction: Any
    features: Mapping[str, float]
    decision: Any
    rolled_back: bool
    feature_names: tuple[str, ...]


def run_prediction_trial(
    components: Mapping[str, Any],
    *,
    trial: Callable[[], CandidateEvaluation],
    decide_features: Callable[[Mapping[str, float]], Any],
    include_rng: bool = True,
) -> PredictionOutcome:
    """Commit a candidate prediction or deploy the pre-update prediction.

    The trial must return both predictions and the unlabeled feature vector.
    The decision callback receives only a validated scalar feature mapping.
    Ground-truth evaluation must happen after this function returns.
    """
    feature_names: tuple[str, ...] = ()
    validated_features: dict[str, float] = {}

    def decide(candidate: CandidateEvaluation) -> Any:
        nonlocal feature_names
        if not isinstance(candidate, CandidateEvaluation):
            raise TypeError("trial must return CandidateEvaluation")
        if candidate.pre_update_prediction is None or candidate.candidate_prediction is None:
            raise ValueError("trial must retain both pre-update and candidate predictions")
        features = validate_unlabeled_features(candidate.features)
        feature_names = tuple(sorted(features))
        validated_features.update(features)
        return decide_features(dict(features))

    outcome: TrialOutcome = run_trial(
        components,
        trial,
        decide,
        include_rng=include_rng,
    )
    pre_update_prediction = _clone_prediction(outcome.value.pre_update_prediction)
    candidate_prediction = _clone_prediction(outcome.value.candidate_prediction)
    prediction = _clone_prediction(
        pre_update_prediction if outcome.rolled_back else candidate_prediction
    )
    return PredictionOutcome(
        prediction=prediction,
        pre_update_prediction=pre_update_prediction,
        candidate_prediction=candidate_prediction,
        features=dict(validated_features),
        decision=outcome.decision,
        rolled_back=outcome.rolled_back,
        feature_names=feature_names,
    )
