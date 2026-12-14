"""Snapshot and restore all mutable state for a trial TTA update."""

from __future__ import annotations

from dataclasses import dataclass
import copy
import random
from typing import Any, Callable, Mapping, TypeVar


def _to_cpu(value: Any) -> Any:
    if hasattr(value, "detach") and hasattr(value, "cpu") and hasattr(value, "clone"):
        return value.detach().cpu().clone()
    if isinstance(value, dict):
        result = copy.copy(value)
        result.clear()
        for key, item in value.items():
            result[key] = _to_cpu(item)
        if hasattr(value, "_metadata"):
            result._metadata = copy.deepcopy(value._metadata)
        return result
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



class StateStore:
    """State-dict wrapper for mutable scalars / counters such as SAM-TTA w_max."""

    def __init__(self, **values: Any):
        self._values = copy.deepcopy(values)

    def get(self, name: str) -> Any:
        return self._values[name]

    def set(self, name: str, value: Any) -> None:
        if name not in self._values:
            raise KeyError(f"unknown state key: {name}")
        self._values[name] = value

    def state_dict(self) -> dict[str, Any]:
        return copy.deepcopy(self._values)

    def load_state_dict(self, state: Mapping[str, Any]) -> None:
        if set(state) != set(self._values):
            raise ValueError("StateStore keys differ from captured keys")
        self._values = copy.deepcopy(dict(state))


@dataclass(frozen=True)
class StateSnapshot:
    component_states: dict[str, Any]
    training_modes: dict[str, dict[str, bool]]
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
    modes: dict[str, dict[str, bool]] = {}
    for name, component in components.items():
        if not name or not callable(getattr(component, "state_dict", None)):
            raise TypeError(f"component {name!r} must expose state_dict()")
        if not callable(getattr(component, "load_state_dict", None)):
            raise TypeError(f"component {name!r} must expose load_state_dict()")
        states[name] = _to_cpu(component.state_dict())
        if callable(getattr(component, "named_modules", None)):
            modes[name] = {
                module_name: bool(module.training)
                for module_name, module in component.named_modules()
                if hasattr(module, "training")
            }
        elif hasattr(component, "training"):
            modes[name] = {"": bool(component.training)}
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
    module_maps: dict[str, dict[str, Any]] = {}
    for name, component in components.items():
        saved_modes = snapshot.training_modes.get(name, {})
        if callable(getattr(component, "named_modules", None)):
            modules = dict(component.named_modules())
            if set(modules) != set(saved_modes):
                raise ValueError(f"module structure differs for component {name!r}")
            module_maps[name] = modules
        elif saved_modes and not (set(saved_modes) == {""} and hasattr(component, "training")):
            raise ValueError(f"component {name!r} cannot restore nested training modes")

    for name, component in components.items():
        component.load_state_dict(_to_cpu(snapshot.component_states[name]))
        saved_modes = snapshot.training_modes.get(name, {})
        if name in module_maps:
            for module_name, mode in saved_modes.items():
                module_maps[name][module_name].training = mode
        elif saved_modes:
            component.training = saved_modes[""]
    if restore_rng and snapshot.rng_state is not None:
        _restore_rng(snapshot.rng_state)


_T = TypeVar("_T")


@dataclass(frozen=True)
class TrialOutcome:
    value: Any
    decision: Any
    rolled_back: bool


def run_trial(
    components: Mapping[str, Any],
    trial: Callable[[], _T],
    decide: Callable[[_T], Any],
    *,
    include_rng: bool = True,
) -> TrialOutcome:
    """Run a candidate update and commit or restore it atomically.

    The decision object must expose a boolean `accepted` attribute.
    Any exception during trial or decision restores the pre-trial state.
    """
    snapshot = capture_state(components, include_rng=include_rng)
    try:
        value = trial()
        decision = decide(value)
        accepted = getattr(decision, "accepted", None)
        if not isinstance(accepted, bool):
            raise TypeError("decision must expose a boolean accepted attribute")
        if not accepted:
            restore_state(components, snapshot, restore_rng=include_rng)
        return TrialOutcome(value=value, decision=decision, rolled_back=not accepted)
    except BaseException:
        restore_state(components, snapshot, restore_rng=include_rng)
        raise
