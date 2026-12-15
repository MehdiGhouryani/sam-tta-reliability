import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.samtta_adapter import (
    build_samtta_state_registry,
    run_samtta_prediction_trial,
    run_samtta_trial,
    update_w_max,
)
from samtta_reliability.controller import CandidateEvaluation
from samtta_reliability.transaction import StateStore


class FakeStateful:
    def __init__(self, value):
        self.value = value

    def state_dict(self):
        return {"value": self.value}

    def load_state_dict(self, state):
        self.value = state["value"]


class SamTTAAdapterTests(unittest.TestCase):
    def make_registry(self):
        components = {
            "student": FakeStateful("student"),
            "anchor": FakeStateful("anchor"),
            "sbct": FakeStateful("sbct"),
            "optimizer": FakeStateful("optimizer"),
            "sbct_optimizer": FakeStateful("sbct_optimizer"),
            "scheduler": FakeStateful("scheduler"),
            "counters": StateStore(w_max=0.0, stream_step=0),
        }
        return build_samtta_state_registry(**components)

    def test_registry_requires_all_distinct_components(self):
        registry = self.make_registry()
        self.assertEqual(
            set(registry),
            {"student", "anchor", "sbct", "optimizer", "sbct_optimizer", "scheduler", "counters"},
        )

    def test_registry_rejects_aliased_components(self):
        shared = FakeStateful("shared")
        with self.assertRaisesRegex(ValueError, "alias the same object"):
            build_samtta_state_registry(
                student=shared,
                anchor=shared,
                sbct=FakeStateful("sbct"),
                optimizer=FakeStateful("optimizer"),
                sbct_optimizer=FakeStateful("sbct_optimizer"),
                scheduler=FakeStateful("scheduler"),
                counters=StateStore(w_max=0.0, stream_step=0),
            )


    def test_registry_requires_mutable_counter_keys(self):
        with self.assertRaisesRegex(ValueError, "missing required keys"):
            build_samtta_state_registry(
                student=FakeStateful("student"),
                anchor=FakeStateful("anchor"),
                sbct=FakeStateful("sbct"),
                optimizer=FakeStateful("optimizer"),
                sbct_optimizer=FakeStateful("sbct_optimizer"),
                scheduler=FakeStateful("scheduler"),
                counters=StateStore(),
            )

    def test_registry_rejects_invalid_stream_counter(self):
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            build_samtta_state_registry(
                student=FakeStateful("student"),
                anchor=FakeStateful("anchor"),
                sbct=FakeStateful("sbct"),
                optimizer=FakeStateful("optimizer"),
                sbct_optimizer=FakeStateful("sbct_optimizer"),
                scheduler=FakeStateful("scheduler"),
                counters=StateStore(w_max=0.0, stream_step=-1),
            )


    def test_running_w_max_accepts_detached_scalar_and_is_monotonic(self):
        class Scalar:
            def __init__(self, value):
                self.value = value

            def detach(self):
                return self

            def item(self):
                return self.value

        counters = StateStore(w_max=0.0, stream_step=0)
        self.assertAlmostEqual(update_w_max(counters, Scalar(0.4)), 0.4)
        self.assertAlmostEqual(update_w_max(counters, Scalar(0.2)), 0.4)
        self.assertAlmostEqual(counters.get("w_max"), 0.4)

    def test_running_w_max_uses_epsilon_when_all_weights_are_zero(self):
        counters = StateStore(w_max=0.0, stream_step=0)
        self.assertEqual(update_w_max(counters, 0.0, eps=1e-5), 1e-5)
        self.assertEqual(counters.get("w_max"), 0.0)


    def test_running_w_max_rejects_invalid_epsilon(self):
        counters = StateStore(w_max=0.0, stream_step=0)
        with self.assertRaisesRegex(TypeError, "numeric scalar"):
            update_w_max(counters, 0.2, eps=True)

    def test_running_w_max_rejects_corrupted_stored_value(self):
        counters = StateStore(w_max=float("nan"), stream_step=0)
        with self.assertRaisesRegex(ValueError, "stored w_max"):
            update_w_max(counters, 0.2)

    def test_running_w_max_rejects_nonfinite_values(self):
        counters = StateStore(w_max=0.0, stream_step=0)
        with self.assertRaisesRegex(ValueError, "finite non-negative"):
            update_w_max(counters, float("nan"))

    def test_trial_rejection_restores_all_samtta_components(self):
        registry = self.make_registry()

        def trial():
            for component in registry.values():
                if isinstance(component, StateStore):
                    component.set("w_max", 0.9)
                    component.set("stream_step", 1)
                else:
                    component.value = "candidate"
            return {"candidate_features": [0.1, 0.2]}

        outcome = run_samtta_trial(
            registry,
            trial,
            lambda _: type("Decision", (), {"accepted": False})(),
            include_rng=False,
        )
        self.assertTrue(outcome.rolled_back)
        self.assertEqual(registry["student"].value, "student")
        self.assertEqual(registry["anchor"].value, "anchor")
        self.assertEqual(registry["sbct"].value, "sbct")
        self.assertEqual(registry["optimizer"].value, "optimizer")
        self.assertEqual(registry["sbct_optimizer"].value, "sbct_optimizer")
        self.assertEqual(registry["scheduler"].value, "scheduler")
        self.assertEqual(registry["counters"].state_dict(), {"w_max": 0.0, "stream_step": 0})


    def test_prediction_trial_advances_stream_after_rejection(self):
        registry = self.make_registry()

        def trial():
            registry["student"].value = "candidate"
            registry["counters"].set("w_max", 0.8)
            registry["counters"].set("stream_step", 99)
            return CandidateEvaluation("source", "candidate", {"uncertainty": 0.2})

        outcome = run_samtta_prediction_trial(
            registry,
            trial=trial,
            decide_features=lambda _: type("Decision", (), {"accepted": False})(),
            include_rng=False,
        )
        self.assertTrue(outcome.rolled_back)
        self.assertEqual(outcome.prediction, "source")
        self.assertEqual(registry["student"].value, "student")
        self.assertEqual(registry["counters"].get("w_max"), 0.0)
        self.assertEqual(registry["counters"].get("stream_step"), 1)

    def test_prediction_trial_advances_stream_after_acceptance(self):
        registry = self.make_registry()

        def trial():
            registry["student"].value = "candidate"
            return CandidateEvaluation("source", "candidate", {"uncertainty": 0.2})

        outcome = run_samtta_prediction_trial(
            registry,
            trial=trial,
            decide_features=lambda _: type("Decision", (), {"accepted": True})(),
            include_rng=False,
        )
        self.assertFalse(outcome.rolled_back)
        self.assertEqual(outcome.prediction, "candidate")
        self.assertEqual(registry["student"].value, "candidate")
        self.assertEqual(registry["counters"].get("stream_step"), 1)

    def test_prediction_trial_exception_restores_state_without_advancing_stream(self):
        registry = self.make_registry()

        def trial():
            registry["student"].value = "candidate"
            raise RuntimeError("candidate failed")

        with self.assertRaisesRegex(RuntimeError, "candidate failed"):
            run_samtta_prediction_trial(
                registry,
                trial=trial,
                decide_features=lambda _: type("Decision", (), {"accepted": True})(),
                include_rng=False,
            )
        self.assertEqual(registry["student"].value, "student")
        self.assertEqual(registry["counters"].get("stream_step"), 0)

    def test_trial_rejects_incomplete_registry(self):
        with self.assertRaisesRegex(ValueError, "invalid SAM-TTA state registry"):
            run_samtta_trial({}, lambda: None, lambda _: None)


if __name__ == "__main__":
    unittest.main()
