"""Snapshot and restore all mutable state for a trial TTA update."""

from __future__ import annotations

from dataclasses import dataclass
import copy
import random
from typing import Any, Mapping


def _to_cpu(value: Any) -> Any:
    if hasattr(value, "detach") and hasattr(value, "cpu") and hasattr(value, "clone"):
        return value.detach().cpu().clone()
    if isinstance(value, dict):
        return type(value)((key, _to_cpu(item)) for key, item in value.items())
    if isinstance(value, list):
        return [_to_cpu(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_to_cpu(item) for item in value)
    return copy.deepcopy(value)


def _optional_rng_snapshot() -> dict[str, Any]:
    state: dict[str, Any] = {"python": random.getstate()}
    try:
        import numpy as np
        state["numpy"] = copy.deepcopy(np.random.get_state())
    except ImportError:
        pass
    try:
        import torch
        state["torch_cpu"] = torch.get_rng_state().clone()
        if torch.cuda.is_available():
            state["torch_cuda"] = [item.clone() for item in torch.cuda.get_rng_state_all()]
    except ImportError:
        pass
    return state


def _restore_rng(state: Mapping[str, Any]) -> None:
    random.setstate(state["python"])
    if "numpy" in state:
        import numpy as np
        np.random.set_state(state["numpy"])
    if "torch_cpu" in state or "torch_cuda" in state:
        import torch
        if "torch_cpu" in state:
            torch.set_rng_state(state["torch_cpu"])
        if "torch_cuda" in state:
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA RNG state was captured but CUDA is unavailable during restore")
            torch.cuda.set_rng_state_all(state["torch_cuda"])


@dataclass(frozen=True)
class StateSnapshot:
    component_states: dict[str, Any]
    training_modes: dict[str, bool]
    rng_state: dict[str, Any] | None


def capture_state(
    components: Mapping[str, Any],
    *,
    include_rng: bool = True,
) -> StateSnapshot:
    """Capture named state_dict/load_state_dict components before a trial update."""
    if not components:
        raise ValueError("at least one stateful component is required")
    states: dict[str, Any] = {}
    modes: dict[str, bool] = {}
    for name, component in components.items():
        if not name or not callable(getattr(component, "state_dict", None)):
            raise TypeError(f"component {name!r} must expose state_dict()")
        if not callable(getattr(component, "load_state_dict", None)):
            raise TypeError(f"component {name!r} must expose load_state_dict()")
        states[name] = _to_cpu(component.state_dict())
        if hasattr(component, "training"):
            modes[name] = bool(component.training)
    return StateSnapshot(
        component_states=states,
        training_modes=modes,
        rng_state=_optional_rng_snapshot() if include_rng else None,
    )


def restore_state(
    components: Mapping[str, Any],
    snapshot: StateSnapshot,
    *,
    restore_rng: bool = True,
) -> None:
    """Restore every captured component; mismatched component sets fail closed."""
    expected = set(snapshot.component_states)
    actual = set(components)
    if actual != expected:
        raise ValueError(
            f"component names differ: missing={sorted(expected - actual)}, "
            f"unexpected={sorted(actual - expected)}"
        )
    for name, component in components.items():
        component.load_state_dict(_to_cpu(snapshot.component_states[name]))
        if name in snapshot.training_modes:
            component.train(snapshot.training_modes[name])
    if restore_rng and snapshot.rng_state is not None:
        _restore_rng(snapshot.rng_state)
