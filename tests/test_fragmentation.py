import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.fragmentation import fragmentation_features, harmful_accepted_area


class FragmentationFeaturesTests(unittest.TestCase):
    def test_disagreement_ratio_and_components(self):
        source = [[0] * 5 for _ in range(5)]
        adapted = [[0] * 5 for _ in range(5)]
        adapted[0][0] = 1
        adapted[0][1] = 1
        adapted[4][4] = 1

        result = fragmentation_features(
            source, adapted, min_component_area=2, connectivity=4
        )
        self.assertEqual(result["n_disagreement_pixels"], 3)
        self.assertAlmostEqual(result["disagreement_ratio"], 3 / 25)
        self.assertEqual(result["n_components_raw"], 2)
        self.assertEqual(result["n_components"], 1)
        self.assertEqual(result["n_components_filtered_out"], 1)
        self.assertEqual(result["component_area_max"], 2)

    def test_connectivity_changes_diagonal_components(self):
        source = [[0] * 3 for _ in range(3)]
        adapted = [[0] * 3 for _ in range(3)]
        adapted[0][0] = 1
        adapted[1][1] = 1

        four = fragmentation_features(source, adapted, min_component_area=1, connectivity=4)
        eight = fragmentation_features(source, adapted, min_component_area=1, connectivity=8)
        self.assertEqual(four["n_components"], 2)
        self.assertEqual(eight["n_components"], 1)

    def test_trajectory_deltas(self):
        source = [[0] * 4 for _ in range(4)]
        previous = [[0] * 4 for _ in range(4)]
        current = [[0] * 4 for _ in range(4)]
        previous[0][0] = 1
        current[0][0] = 1
        current[3][3] = 1

        result = fragmentation_features(
            source,
            current,
            previous_adapted_mask=previous,
            min_component_area=1,
            connectivity=4,
        )
        self.assertEqual(result["previous_n_components"], 1)
        self.assertEqual(result["delta_n_components"], 1)
        self.assertAlmostEqual(result["delta_disagreement_ratio"], 1 / 16)

    def test_entropy_only_on_disagreement_pixels(self):
        source = [[0, 0], [0, 0]]
        adapted = [[1, 0], [0, 0]]
        probs = [[0.5, 0.99], [0.99, 0.99]]
        result = fragmentation_features(source, adapted, probabilities=probs, min_component_area=1)
        self.assertAlmostEqual(result["mean_binary_entropy_on_disagreement"], 0.6931471805599453)

    def test_ha_uses_full_disagreement_area_as_denominator(self):
        source = [[0] * 5 for _ in range(5)]
        adapted = [[0] * 5 for _ in range(5)]
        gt = [[0] * 5 for _ in range(5)]
        for y in range(2):
            for x in range(2):
                adapted[y][x] = 1
        adapted[4][4] = 1

        result = harmful_accepted_area(
            source, adapted, gt, min_component_area=4, connectivity=4
        )
        self.assertEqual(result["disagreement_area"], 5)
        self.assertEqual(result["harmful_area"], 4)
        self.assertEqual(result["n_components_ignored"], 1)
        self.assertAlmostEqual(result["ha"], 0.8)

    def test_ha_zero_when_update_corrects_errors(self):
        source = [[1, 1], [1, 1]]
        adapted = [[0, 0], [0, 0]]
        gt = [[0, 0], [0, 0]]
        result = harmful_accepted_area(
            source, adapted, gt, min_component_area=1, connectivity=4
        )
        self.assertEqual(result["ha"], 0.0)
        self.assertEqual(result["harmful_area"], 0)

    def test_ha_zero_when_no_disagreement(self):
        mask = [[0, 1], [1, 0]]
        result = harmful_accepted_area(mask, mask, mask, min_component_area=1)
        self.assertEqual(result["ha"], 0.0)
        self.assertEqual(result["disagreement_area"], 0)


    def test_rejects_probability_maps_as_binary_masks(self):
        with self.assertRaisesRegex(ValueError, "threshold probabilities first"):
            fragmentation_features([[0.2]], [[0.8]], min_component_area=1)

    def test_shape_mismatch_rejected(self):
        with self.assertRaisesRegex(ValueError, "identical shapes"):
            fragmentation_features([[0, 0]], [[0]])


    def test_rejects_non_integer_component_area(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            fragmentation_features([[0]], [[1]], min_component_area=True)

    def test_bad_probability_rejected(self):
        with self.assertRaisesRegex(ValueError, "in \\[0, 1\\]"):
            fragmentation_features([[0]], [[1]], probabilities=[[1.5]], min_component_area=1)


if __name__ == "__main__":
    unittest.main()
