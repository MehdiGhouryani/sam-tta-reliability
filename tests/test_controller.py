import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.controller import CandidateEvaluation, run_prediction_trial
from samtta_reliability.features import build_prediction_features
from samtta_reliability.transaction import StateStore


class FakeStateful:
    def __init__(self, value):
        self.value = value

    def state_dict(self):
        return {"value": self.value}

    def load_state_dict(self, state):
        self.value = state["value"]


class PredictionControllerTests(unittest.TestCase):

    def test_candidate_evaluation_clones_predictions_at_capture_time(self):
        pre_update = [[0, 1]]
        candidate = [[1, 1]]
        evaluation = CandidateEvaluation(pre_update, candidate, {"uncertainty": 0.2})
        pre_update[0][0] = 9
        candidate[0][0] = 9
        self.assertEqual(evaluation.pre_update_prediction, [[0, 1]])
        self.assertEqual(evaluation.candidate_prediction, [[1, 1]])

    def test_rejection_restores_state_and_deploys_pre_update_prediction(self):
        model = FakeStateful("source")
        counters = StateStore(stream_step=0)
        components = {"model": model, "counters": counters}
        seen = {}

        def trial():
            model.value = "candidate"
            counters.set("stream_step", 1)
            return CandidateEvaluation(
                pre_update_prediction="source-mask",
                candidate_prediction="candidate-mask",
                features={"uncertainty": 0.2, "mask_disagreement": 0.1},
            )

        def decide(features):
            seen.update(features)
            return type("Decision", (), {"accepted": False})()

        outcome = run_prediction_trial(
            components,
            trial=trial,
            decide_features=decide,
            include_rng=False,
        )

        self.assertEqual(outcome.prediction, "source-mask")
        self.assertEqual(outcome.pre_update_prediction, "source-mask")
        self.assertEqual(outcome.candidate_prediction, "candidate-mask")
        self.assertEqual(outcome.features, {"uncertainty": 0.2, "mask_disagreement": 0.1})
        self.assertTrue(outcome.rolled_back)
        self.assertEqual(model.value, "source")
        self.assertEqual(counters.get("stream_step"), 0)
        self.assertEqual(seen, {"uncertainty": 0.2, "mask_disagreement": 0.1})
        self.assertEqual(outcome.feature_names, ("mask_disagreement", "uncertainty"))

    def test_acceptance_keeps_state_and_deploys_candidate_prediction(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation(
                pre_update_prediction="source-mask",
                candidate_prediction="candidate-mask",
                features={"predicted_iou": 0.8},
            )

        outcome = run_prediction_trial(
            {"model": model},
            trial=trial,
            decide_features=lambda _: type("Decision", (), {"accepted": True})(),
            include_rng=False,
        )

        self.assertEqual(outcome.prediction, "candidate-mask")
        self.assertFalse(outcome.rolled_back)
        self.assertEqual(model.value, "candidate")

    def test_ground_truth_feature_rejects_and_rolls_back(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation(
                pre_update_prediction="source-mask",
                candidate_prediction="candidate-mask",
                features={"gt_mask_path": "private/mask.png"},
            )

        with self.assertRaisesRegex(ValueError, "forbidden field"):
            run_prediction_trial(
                {"model": model},
                trial=trial,
                decide_features=lambda _: type("Decision", (), {"accepted": True})(),
                include_rng=False,
            )
        self.assertEqual(model.value, "source")

    def test_decision_receives_features_not_predictions(self):
        seen = []
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation(
                pre_update_prediction="source-mask",
                candidate_prediction="secret-candidate-prediction",
                features={"uncertainty": 0.4},
            )

        def decide(features):
            seen.append(features)
            self.assertNotIn("prediction", features)
            self.assertNotIn("candidate_prediction", features)
            return type("Decision", (), {"accepted": True})()

        run_prediction_trial(
            {"model": model},
            trial=trial,
            decide_features=decide,
            include_rng=False,
        )
        self.assertEqual(seen, [{"uncertainty": 0.4}])


    def test_missing_pre_or_candidate_prediction_fails_and_rolls_back(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation(None, "candidate-mask", {"uncertainty": 0.2})

        with self.assertRaisesRegex(ValueError, "retain both"):
            run_prediction_trial(
                {"model": model},
                trial=trial,
                decide_features=lambda _: type("Decision", (), {"accepted": True})(),
                include_rng=False,
            )
        self.assertEqual(model.value, "source")


    def test_prediction_features_drive_transactional_rejection(self):
        model = FakeStateful("before")
        pre_mask = [[0, 0], [0, 1]]
        candidate_mask = [[1, 0], [0, 1]]

        def trial():
            model.value = "after"
            features = build_prediction_features(
                pre_mask,
                candidate_mask,
                pre_update_iou=0.6,
                candidate_iou=0.4,
                min_component_area=1,
            )
            return CandidateEvaluation(pre_mask, candidate_mask, features)

        outcome = run_prediction_trial(
            {"model": model},
            trial=trial,
            decide_features=lambda features: type(
                "Decision", (), {"accepted": features["predicted_iou_delta"] >= 0}
            )(),
            include_rng=False,
        )
        self.assertTrue(outcome.rolled_back)
        self.assertEqual(outcome.prediction, pre_mask)
        self.assertEqual(model.value, "before")



    def test_deployed_prediction_isolated_from_paired_output_records(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation([[0, 1]], [[1, 1]], {"uncertainty": 0.2})

        outcome = run_prediction_trial(
            {"model": model},
            trial=trial,
            decide_features=lambda _: type("Decision", (), {"accepted": False})(),
            include_rng=False,
        )
        outcome.prediction[0][0] = 9
        self.assertEqual(outcome.pre_update_prediction, [[0, 1]])

    def test_decision_callback_cannot_mutate_returned_feature_record(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation("source-mask", "candidate-mask", {"uncertainty": 0.4})

        def decide(features):
            features["uncertainty"] = 99.0
            return type("Decision", (), {"accepted": True})()

        outcome = run_prediction_trial(
            {"model": model},
            trial=trial,
            decide_features=decide,
            include_rng=False,
        )
        self.assertEqual(outcome.features, {"uncertainty": 0.4})

    def test_decision_exception_rolls_back(self):
        model = FakeStateful("source")

        def trial():
            model.value = "candidate"
            return CandidateEvaluation("source-mask", "candidate-mask", {"uncertainty": 0.4})

        with self.assertRaisesRegex(RuntimeError, "decision failed"):
            run_prediction_trial(
                {"model": model},
                trial=trial,
                decide_features=lambda _: (_ for _ in ()).throw(RuntimeError("decision failed")),
                include_rng=False,
            )
        self.assertEqual(model.value, "source")


if __name__ == "__main__":
    unittest.main()
