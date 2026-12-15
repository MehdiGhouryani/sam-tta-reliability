"""Utilities for reliability analysis of SAM-TTA experiments."""

from .controller import CandidateEvaluation, PredictionOutcome, run_prediction_trial
from .decision import (
    BenefitBounds,
    BenefitPolicy,
    EvidenceLimits,
    EvidenceObservation,
    UpdateDecision,
    decide_update,
    evidence_sufficient,
)
from .features import build_prediction_features
from .inference import load_unlabeled_manifest, validate_unlabeled_features
from .prompts import transform_prompt_to_sam_canvas
from .track_b import PreparedTrackBCase, TrackBManifestDataset
from .runner import run_pinned_samtta_case
from .samtta_adapter import (
    build_samtta_state_registry,
    run_samtta_prediction_trial,
    run_samtta_trial,
    update_w_max,
)
from .transaction import (
    StateStore,
    TrialOutcome,
    capture_state,
    restore_state,
    run_trial,
)

__version__ = "0.1.0"

__all__ = [
    "BenefitBounds",
    "BenefitPolicy",
    "CandidateEvaluation",
    "EvidenceLimits",
    "EvidenceObservation",
    "PredictionOutcome",
    "PreparedTrackBCase",
    "StateStore",
    "TrackBManifestDataset",
    "TrialOutcome",
    "UpdateDecision",
    "build_prediction_features",
    "build_samtta_state_registry",
    "capture_state",
    "decide_update",
    "evidence_sufficient",
    "restore_state",
    "run_pinned_samtta_case",
    "run_prediction_trial",
    "run_samtta_prediction_trial",
    "run_samtta_trial",
    "run_trial",
    "load_unlabeled_manifest",
    "update_w_max",
    "validate_unlabeled_features",
    "transform_prompt_to_sam_canvas",
]
