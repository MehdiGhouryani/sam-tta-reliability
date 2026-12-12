import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.analysis import analyze_rows


class AnalyzeRowsTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"case_id": "case-a", "seed": "0", "dice_source": "80", "dice_tta": "78", "hd95_source": "10", "hd95_tta": "12"},
            {"case_id": "case-a", "seed": "1", "dice_source": "80", "dice_tta": "76", "hd95_source": "10", "hd95_tta": "14"},
            {"case_id": "case-b", "seed": "0", "dice_source": "70", "dice_tta": "71", "hd95_source": "20", "hd95_tta": "19"},
            {"case_id": "case-b", "seed": "1", "dice_source": "70", "dice_tta": "73", "hd95_source": "20", "hd95_tta": "17"},
        ]

    def test_groups_seeds_before_case_level_classification(self):
        effects, summary = analyze_rows(self.rows)
        self.assertEqual(len(effects), 2)
        self.assertEqual(effects[0]["case_id"], "case-a")
        self.assertEqual(effects[0]["delta_dice_mean"], -3.0)
        self.assertEqual(effects[0]["dice_effect"], "harmful")
        self.assertEqual(effects[1]["delta_dice_mean"], 2.0)
        self.assertEqual(effects[1]["dice_effect"], "useful")
        self.assertEqual(summary["case_level"]["classification"]["harmful"], 1)
        self.assertEqual(summary["case_level"]["classification"]["useful"], 1)
        self.assertEqual(summary["n_case_seed_rows"], 4)
        self.assertEqual(summary["n_cases"], 2)

    def test_hd95_direction_is_reversed(self):
        effects, summary = analyze_rows(self.rows)
        self.assertEqual(effects[0]["hd95_effect"], "harmful")
        self.assertEqual(effects[1]["hd95_effect"], "useful")
        self.assertEqual(summary["case_level"]["hd95_classification"]["harmful"], 1)

    def test_neutral_band(self):
        rows = [{"case_id": "x", "dice_source": "80", "dice_tta": "80.2"}]
        effects, _ = analyze_rows(rows, dice_neutral_band=0.5)
        self.assertEqual(effects[0]["dice_effect"], "neutral")

    def test_small_values_are_interpreted_as_percentages_not_fractions(self):
        rows = [{"case_id": "x", "dice_source": "0.8", "dice_tta": "0.9"}]
        effects, summary = analyze_rows(rows)
        self.assertAlmostEqual(effects[0]["delta_dice_mean"], 0.1)
        self.assertEqual(summary["dice_scale"], "percent")

    def test_source_dice_must_match_across_seeds(self):
        rows = [
            {"case_id": "x", "seed": "0", "dice_source": "80", "dice_tta": "81"},
            {"case_id": "x", "seed": "1", "dice_source": "79", "dice_tta": "82"},
        ]
        with self.assertRaisesRegex(ValueError, "Source-only Dice must be identical"):
            analyze_rows(rows)

    def test_source_hd95_must_match_across_seeds(self):
        rows = [
            {"case_id": "x", "seed": "0", "dice_source": "80", "dice_tta": "81", "hd95_source": "10", "hd95_tta": "9"},
            {"case_id": "x", "seed": "1", "dice_source": "80", "dice_tta": "82", "hd95_source": "11", "hd95_tta": "8"},
        ]
        with self.assertRaisesRegex(ValueError, "Source-only HD95 must be identical"):
            analyze_rows(rows)

    def test_mixed_metric_basis_rejected(self):
        rows = [
            {"case_id": "x", "seed": "0", "dice_source": "80", "dice_tta": "81", "metric_basis": "native_2d"},
            {"case_id": "x", "seed": "1", "dice_source": "80", "dice_tta": "82", "metric_basis": "padded_1024"},
        ]
        with self.assertRaisesRegex(ValueError, "Cannot mix metric_basis"):
            analyze_rows(rows)

    def test_partial_metric_basis_rejected(self):
        rows = [
            {"case_id": "x", "seed": "0", "dice_source": "80", "dice_tta": "81", "metric_basis": "native_2d"},
            {"case_id": "y", "seed": "0", "dice_source": "70", "dice_tta": "71"},
        ]
        with self.assertRaisesRegex(ValueError, "metric_basis must be supplied"):
            analyze_rows(rows)

    def test_duplicate_case_seed_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate case_id/seed"):
            analyze_rows(self.rows + [self.rows[0]])

    def test_partial_hd95_rejected(self):
        rows = [
            {"case_id": "a", "dice_source": "80", "dice_tta": "81", "hd95_source": "10", "hd95_tta": "9"},
            {"case_id": "b", "dice_source": "70", "dice_tta": "71"},
        ]
        with self.assertRaisesRegex(ValueError, "HD95 must be supplied"):
            analyze_rows(rows)


if __name__ == "__main__":
    unittest.main()
