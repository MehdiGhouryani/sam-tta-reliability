import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.features import build_prediction_features


class PredictionFeatureTests(unittest.TestCase):
    def test_builds_scalar_features_from_prediction_pair(self):
        before = [
            [0, 0, 0, 0],
            [0, 1, 1, 0],
            [0, 1, 1, 0],
            [0, 0, 0, 0],
        ]
        candidate = [
            [0, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 0],
        ]
        probabilities = [
            [0.1, 0.1, 0.1, 0.1],
            [0.1, 0.9, 0.2, 0.1],
            [0.1, 0.2, 0.9, 0.1],
            [0.1, 0.1, 0.1, 0.1],
        ]

        features = build_prediction_features(
            before,
            candidate,
            pre_update_iou=0.7,
            candidate_iou=0.8,
            candidate_probabilities=probabilities,
            min_component_area=1,
            connectivity=4,
        )

        self.assertEqual(features["disagreement_ratio"], 0.125)
        self.assertEqual(features["n_components"], 2.0)
        self.assertAlmostEqual(features["predicted_iou_delta"], 0.1)
        self.assertGreater(features["mean_binary_entropy_on_disagreement"], 0.0)
        self.assertTrue(all(isinstance(value, float) for value in features.values()))

    def test_includes_within_case_trajectory_deltas(self):
        before = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        previous = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        candidate = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
        features = build_prediction_features(
            before,
            candidate,
            previous_candidate_mask=previous,
            min_component_area=1,
        )
        self.assertIn("delta_disagreement_ratio", features)
        self.assertIn("delta_n_components", features)

    def test_rejects_invalid_predicted_iou(self):
        with self.assertRaisesRegex(ValueError, "candidate_iou must be finite"):
            build_prediction_features(
                [[0, 1], [1, 0]],
                [[0, 0], [1, 0]],
                candidate_iou=1.2,
            )


if __name__ == "__main__":
    unittest.main()
