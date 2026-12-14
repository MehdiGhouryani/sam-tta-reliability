"""State registry adapter for the pinned SAM-TTA training loop."""

from __future__ import annotations

from typing import Any, Callable, Mapping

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

    identities: dict[int, str] = {}
    for name in _REQUIRED_COMPONENTS:
        component = components[name]
        if component is None:
            raise ValueError(f"missing required SAM-TTA state component: {name}")
        if id(component) in identities:
            raise ValueError(
                f"SAM-TTA components {identities[id(component)]!r} and {name!r} alias the same object"
            )
        identities[id(component)] = name
        if not callable(getattr(component, "state_dict", None)):
            raise TypeError(f"SAM-TTA component {name!r} must expose state_dict()")
        if not callable(getattr(component, "load_state_dict", None)):
            raise TypeError(f"SAM-TTA component {name!r} must expose load_state_dict()")
    return components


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
    return run_trial(components, trial, decide, include_rng=include_rng)
