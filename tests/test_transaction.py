import random
from collections import OrderedDict
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.transaction import StateStore, capture_state, restore_state, run_trial


class FakeStateful:
    def __init__(self, value, training=True):
        self.value = value
        self.training = training

    def state_dict(self):
        return {"value": self.value}

    def load_state_dict(self, state):
        self.value = state["value"]

    def train(self, mode=True):
        self.training = bool(mode)
        return self






class MetadataStateful:
    def __init__(self):
        self.training = True
        self.loaded = OrderedDict(weight=[1])
        self.loaded._metadata = {"": {"version": 3}}

    def state_dict(self):
        state = OrderedDict(weight=list(self.loaded["weight"]))
        state._metadata = self.loaded._metadata
        return state

    def load_state_dict(self, state):
        self.loaded = state


class FakeTensor:
    def __init__(self, value):
        self.value = value
        self.device = "cpu"
        self.dtype = "float32"

    def detach(self):
        return self

    def cpu(self):
        return self

    def clone(self):
        return FakeTensor(self.value)

    def to(self, **kwargs):
        return self.clone()

    def copy_(self, other):
        self.value = other.value
        return self


class FakeParameter(FakeTensor):
    def __init__(self, value, requires_grad=True, grad=None):
        super().__init__(value)
        self.requires_grad = requires_grad
        self.grad = grad

    def requires_grad_(self, value):
        self.requires_grad = bool(value)
        return self


class FakeModule(FakeStateful):
    def __init__(self, value, training=True, children=None):
        super().__init__(value, training)
        self.children = children or {}
        self.running = FakeTensor(2)
        self.weight = FakeParameter(3, grad=FakeTensor(4))

    def state_dict(self):
        return {"value": self.value, "weight": self.weight.clone()}

    def load_state_dict(self, state):
        self.value = state["value"]
        self.weight.copy_(state["weight"])

    def named_modules(self, prefix=""):
        yield prefix, self
        for name, child in self.children.items():
            child_prefix = f"{prefix}.{name}" if prefix else name
            yield from child.named_modules(child_prefix)

    def named_buffers(self, prefix=""):
        yield (f"{prefix}.running" if prefix else "running"), self.running
        for name, child in self.children.items():
            child_prefix = f"{prefix}.{name}" if prefix else name
            yield from child.named_buffers(child_prefix)

    def named_parameters(self, prefix=""):
        yield (f"{prefix}.weight" if prefix else "weight"), self.weight
        for name, child in self.children.items():
            child_prefix = f"{prefix}.{name}" if prefix else name
            yield from child.named_parameters(child_prefix)


class TransactionTests(unittest.TestCase):
    def test_restores_all_components_and_training_mode(self):
        model = FakeStateful({"weight": [1, 2]}, training=True)
        teacher = FakeStateful({"weight": [3]}, training=False)
        components = {"model": model, "teacher": teacher}
        snapshot = capture_state(components, include_rng=False)

        model.value["weight"][0] = 99
        teacher.value["weight"][0] = 88
        model.training = False
        teacher.training = True

        restore_state(components, snapshot)
        self.assertEqual(model.value, {"weight": [1, 2]})
        self.assertEqual(teacher.value, {"weight": [3]})
        self.assertTrue(model.training)
        self.assertFalse(teacher.training)

    def test_snapshot_is_independent_of_later_mutation(self):
        model = FakeStateful({"nested": {"values": [1, 2]}})
        snapshot = capture_state({"model": model}, include_rng=False)
        model.value["nested"]["values"][0] = 9
        restore_state({"model": model}, snapshot)
        self.assertEqual(model.value["nested"]["values"], [1, 2])

    def test_component_set_mismatch_fails_closed(self):
        snapshot = capture_state({"model": FakeStateful(1)}, include_rng=False)
        with self.assertRaisesRegex(ValueError, "component names differ"):
            restore_state({"model": FakeStateful(1), "extra": FakeStateful(2)}, snapshot)

    def test_python_rng_is_restored(self):
        random.seed(42)
        snapshot = capture_state({"model": FakeStateful(1)}, include_rng=True)
        expected = random.random()
        random.random()
        restore_state({"model": FakeStateful(2)}, snapshot)
        self.assertEqual(random.random(), expected)


    def test_state_store_restores_scalar_counters(self):
        model = FakeStateful(1)
        counters = StateStore(w_max=0.25, step=4)
        components = {"model": model, "counters": counters}
        snapshot = capture_state(components, include_rng=False)
        model.value = 2
        counters.set("w_max", 0.9)
        counters.set("step", 9)
        restore_state(components, snapshot)
        self.assertEqual(model.value, 1)
        self.assertEqual(counters.state_dict(), {"w_max": 0.25, "step": 4})

    def test_rejected_trial_rolls_back_all_components(self):
        model = FakeStateful(1)
        counters = StateStore(w_max=0.0)
        components = {"model": model, "counters": counters}

        def trial():
            model.value = 9
            counters.set("w_max", 0.8)
            return "candidate"

        decision = run_trial(
            components, trial, lambda _: type("Decision", (), {"accepted": False})(),
            include_rng=False,
        )
        self.assertTrue(decision.rolled_back)
        self.assertEqual(model.value, 1)
        self.assertEqual(counters.get("w_max"), 0.0)

    def test_accepted_trial_keeps_candidate_state(self):
        model = FakeStateful(1)
        components = {"model": model}

        def trial():
            model.value = 7
            return 7

        outcome = run_trial(
            components, trial, lambda _: type("Decision", (), {"accepted": True})(),
            include_rng=False,
        )
        self.assertFalse(outcome.rolled_back)
        self.assertEqual(model.value, 7)

    def test_trial_exception_rolls_back(self):
        model = FakeStateful(1)
        components = {"model": model}

        def trial():
            model.value = 8
            raise RuntimeError("trial failed")

        with self.assertRaisesRegex(RuntimeError, "trial failed"):
            run_trial(components, trial, lambda _: None, include_rng=False)
        self.assertEqual(model.value, 1)

    def test_invalid_decision_rolls_back(self):
        model = FakeStateful(1)
        components = {"model": model}

        def trial():
            model.value = 8
            return None

        with self.assertRaisesRegex(TypeError, "boolean accepted"):
            run_trial(components, trial, lambda _: object(), include_rng=False)
        self.assertEqual(model.value, 1)


    def test_restores_nested_module_training_modes_without_flattening(self):
        child = FakeModule(2, training=False)
        root = FakeModule(1, training=True, children={"child": child})
        snapshot = capture_state({"model": root}, include_rng=False)
        root.training = False
        child.training = True
        restore_state({"model": root}, snapshot)
        self.assertTrue(root.training)
        self.assertFalse(child.training)


    def test_restores_nonpersistent_buffers_requires_grad_and_gradients(self):
        child = FakeModule(2)
        root = FakeModule(1, children={"child": child})
        snapshot = capture_state({"model": root}, include_rng=False)

        root.running.value = 90
        root.weight.value = 91
        root.weight.requires_grad_(False)
        root.weight.grad = FakeTensor(92)
        child.running.value = 93
        child.weight.grad = None

        restore_state({"model": root}, snapshot)
        self.assertEqual(root.running.value, 2)
        self.assertEqual(root.weight.value, 3)
        self.assertTrue(root.weight.requires_grad)
        self.assertEqual(root.weight.grad.value, 4)
        self.assertEqual(child.running.value, 2)
        self.assertEqual(child.weight.grad.value, 4)

    def test_module_topology_mismatch_fails_before_loading_state(self):
        root = FakeModule(1, children={"child": FakeModule(2)})
        snapshot = capture_state({"model": root}, include_rng=False)
        changed = FakeModule(99, children={"other": FakeModule(88)})
        with self.assertRaisesRegex(ValueError, "module structure differs"):
            restore_state({"model": changed}, snapshot)
        self.assertEqual(changed.value, 99)


    def test_preserves_ordered_state_dict_metadata(self):
        model = MetadataStateful()
        snapshot = capture_state({"model": model}, include_rng=False)
        model.loaded._metadata[""]["version"] = 9
        restore_state({"model": model}, snapshot)
        self.assertEqual(model.loaded._metadata[""]["version"], 3)

    def test_component_must_be_stateful(self):
        with self.assertRaisesRegex(TypeError, "state_dict"):
            capture_state({"not_stateful": object()}, include_rng=False)


if __name__ == "__main__":
    unittest.main()
