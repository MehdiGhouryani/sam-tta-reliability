"""State registry adapter for the pinned SAM-TTA training loop."""

from __future__ import annotations

import math
from typing import Any, Callable, Mapping

from .controller import CandidateEvaluation, PredictionOutcome, run_prediction_trial
from .transaction import StateStore, TrialOutcome, run_trial


_REQUIRED_COMPONENTS = (
    "student",
    "anchor",
    "sbct",
    "optimizer",
    "sbct_optimizer",
    "scheduler",
    "counters",
)


def build_samtta_state_registry(
    *,
    student: Any,
    anchor: Any,
    sbct: Any,
    optimizer: Any,
    sbct_optimizer: Any,
    scheduler: Any,
    counters: StateStore,
) -> dict[str, Any]:
    """Build the complete mutable-state registry for SAM-TTA.

    Map upstream names as follows:
    student=model, anchor=anchor_model, sbct=transform_auto,
    optimizer=optimizer, sbct_optimizer=optimizer_auto,
    scheduler=scheduler, counters=StateStore(w_max=..., stream_step=...).
    """
    components = {
        "student": student,
        "anchor": anchor,
        "sbct": sbct,
        "optimizer": optimizer,
        "sbct_optimizer": sbct_optimizer,
        "scheduler": scheduler,
        "counters": counters,
    }
    if not isinstance(counters, StateStore):
        raise TypeError("counters must be a StateStore containing all mutable scalar state")
    counter_state = counters.state_dict()
    required_counters = {"w_max", "stream_step"}
    if not required_counters.issubset(counter_state):
        raise ValueError(
            f"counters missing required keys: {sorted(required_counters - set(counter_state))}"
        )
    w_max = counter_state["w_max"]
    if type(w_max) not in (int, float) or not math.isfinite(w_max) or w_max < 0:
        raise ValueError("counter w_max must be finite and non-negative")
    stream_step = counter_state["stream_step"]
    if type(stream_step) is not int or stream_step < 0:
        raise ValueError("counter stream_step must be a non-negative integer")

    identities: dict[int, str] = {}
    for name in _REQUIRED_COMPONENTS:
        component = components[name]
        if component is None:
            raise ValueError(f"missing required SAM-TTA state component: {name}")
        if id(component) in identities:
            previous = identities[id(component)]
            raise ValueError(
                f"SAM-TTA components {previous!r} and {name!r} alias the same object"
            )
        identities[id(component)] = name
        if not callable(getattr(component, "state_dict", None)):
            raise TypeError(f"SAM-TTA component {name!r} must expose state_dict()")
        if not callable(getattr(component, "load_state_dict", None)):
            raise TypeError(f"SAM-TTA component {name!r} must expose load_state_dict()")
    return components



def update_w_max(counters: StateStore, value: Any, *, eps: float = 1e-6) -> float:
    """Update the SAM-TTA running IoU-loss weight as a plain scalar.

    The upstream code assigns a detached scalar tensor to w_max. Storing its
    numeric value avoids carrying an unregistered tensor outside the snapshot.
    """
    if not isinstance(counters, StateStore):
        raise TypeError("counters must be a StateStore")
    if isinstance(eps, bool) or not isinstance(eps, (int, float)):
        raise TypeError("eps must be a numeric scalar")
    if not math.isfinite(eps) or eps <= 0:
        raise ValueError("eps must be finite and positive")
    if hasattr(value, "detach"):
        value = value.detach()
    if hasattr(value, "item"):
        value = value.item()
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("w value must be a finite non-negative scalar")
    current = counters.get("w_max")
    if type(current) not in (int, float) or not math.isfinite(current) or current < 0:
        raise ValueError("stored w_max must be finite and non-negative")
    updated = max(float(current), float(value))
    counters.set("w_max", updated)
    return max(updated, eps)


def run_samtta_trial(
    components: Mapping[str, Any],
    trial: Callable[[], Any],
    decide: Callable[[Any], Any],
    *,
    include_rng: bool = True,
) -> TrialOutcome:
    """Execute one candidate update with complete registered-state rollback."""
    if set(components) != set(_REQUIRED_COMPONENTS):
        missing = sorted(set(_REQUIRED_COMPONENTS) - set(components))
        extra = sorted(set(components) - set(_REQUIRED_COMPONENTS))
        raise ValueError(f"invalid SAM-TTA state registry: missing={missing}, extra={extra}")
    if not isinstance(components["counters"], StateStore):
        raise TypeError("SAM-TTA registry counters must be a StateStore")
    return run_trial(components, trial, decide, include_rng=include_rng)


def run_samtta_prediction_trial(
    components: Mapping[str, Any],
    *,
    trial: Callable[[], CandidateEvaluation],
    decide_features: Callable[[Mapping[str, float]], Any],
    include_rng: bool = True,
) -> PredictionOutcome:
    """Run one SAM-TTA case and advance the stream counter after commit / rollback.

    The seven-component registry must be created once per stream. The trial
    callback owns only the candidate update; stream_step is advanced here so
    a rejected update still consumes exactly one case.
    """
    if set(components) != set(_REQUIRED_COMPONENTS):
        missing = sorted(set(_REQUIRED_COMPONENTS) - set(components))
        extra = sorted(set(components) - set(_REQUIRED_COMPONENTS))
        raise ValueError(f"invalid SAM-TTA state registry: missing={missing}, extra={extra}")
    counters = components["counters"]
    if not isinstance(counters, StateStore):
        raise TypeError("SAM-TTA registry counters must be a StateStore")
    stream_step = counters.get("stream_step")
    if type(stream_step) is not int or stream_step < 0:
        raise ValueError("counter stream_step must be a non-negative integer")

    outcome = run_prediction_trial(
        components,
        trial=trial,
        decide_features=decide_features,
        include_rng=include_rng,
    )
    counters.set("stream_step", stream_step + 1)
    return outcome
