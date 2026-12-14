import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.transaction import capture_state, restore_state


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

    def test_component_must_be_stateful(self):
        with self.assertRaisesRegex(TypeError, "state_dict"):
            capture_state({"not_stateful": object()}, include_rng=False)


if __name__ == "__main__":
    unittest.main()
