import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.group_conformal import fit_group_conformal


class GroupConformalTests(unittest.TestCase):
    def test_uses_max_residual_per_group(self):
        result = fit_group_conformal(
            targets=[1.0, 3.0, 2.0, 5.0],
            predictions=[0.0, 1.0, 2.0, 4.0],
            group_ids=["a", "a", "b", "c"],
            alpha=0.25,
        )
        self.assertEqual(result.n_groups, 3)
        self.assertEqual(dict(result.group_scores), {"a": 2.0, "b": 0.0, "c": 1.0})
        self.assertEqual(result.radius, 2.0)

    def test_three_calibration_groups_cannot_give_finite_90_percent_radius(self):
        result = fit_group_conformal(
            targets=[1.0, 2.0, 3.0],
            predictions=[0.0, 0.0, 0.0],
            group_ids=["seq-a", "seq-b", "seq-c"],
            alpha=0.1,
        )
        self.assertTrue(math.isinf(result.radius))
        self.assertEqual(result.interval(0.5), (-math.inf, math.inf))

    def test_nine_groups_uses_max_score_for_90_percent(self):
        result = fit_group_conformal(
            targets=list(range(1, 10)),
            predictions=[0.0] * 9,
            group_ids=[f"g{i}" for i in range(9)],
            alpha=0.1,
        )
        self.assertEqual(result.radius, 9.0)

    def test_interval_is_symmetric(self):
        result = fit_group_conformal(
            targets=[1.0, 2.0, 3.0],
            predictions=[0.0, 0.0, 0.0],
            group_ids=["a", "b", "c"],
            alpha=0.5,
        )
        self.assertEqual(result.interval(10.0), (7.0, 13.0))

    def test_mismatched_lengths_rejected(self):
        with self.assertRaisesRegex(ValueError, "equal non-zero length"):
            fit_group_conformal([1.0], [1.0, 2.0], ["a"])

    def test_nonfinite_values_rejected(self):
        with self.assertRaisesRegex(ValueError, "must be finite"):
            fit_group_conformal([float("nan")], [0.0], ["a"])

    def test_empty_group_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty values"):
            fit_group_conformal([1.0], [0.0], [""])

    def test_invalid_alpha_rejected(self):
        with self.assertRaisesRegex(ValueError, "strictly between"):
            fit_group_conformal([1.0], [0.0], ["a"], alpha=1.0)


if __name__ == "__main__":
    unittest.main()
