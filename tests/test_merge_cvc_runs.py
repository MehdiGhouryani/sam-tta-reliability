import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from merge_cvc_runs import merge_runs


class MergeCVCRunsTests(unittest.TestCase):
    def _write(self, path: Path, rows):
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=["basename", "dice", "hd95_pool"]
            )
            writer.writeheader()
            writer.writerows(rows)

    def test_merges_source_and_seed_runs_in_stream_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root / "E0_per_case.csv", [
                {"basename": "frame_01", "dice": "80", "hd95_pool": "10"},
                {"basename": "frame_02", "dice": "70", "hd95_pool": "20"},
            ])
            for seed in (0, 1):
                self._write(root / f"seed{seed}_per_case.csv", [
                    {"basename": "frame_01", "dice": str(81 + seed), "hd95_pool": str(9 - seed)},
                    {"basename": "frame_02", "dice": str(69 + seed), "hd95_pool": str(21 - seed)},
                ])
            output = root / "merged.csv"
            count = merge_runs(root, output, seeds=(0, 1))
            self.assertEqual(count, 4)
            with output.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual([r["case_id"] for r in rows], [
                "frame_01", "frame_02", "frame_01", "frame_02"
            ])
            self.assertEqual([r["seed"] for r in rows], ["0", "0", "1", "1"])
            self.assertEqual(rows[0]["dice_source"], "80.0")
            self.assertEqual(rows[0]["dice_tta"], "81.0")
            self.assertEqual(rows[0]["metric_basis"], "native_2d_hd95_pool")

    def test_rejects_different_stream_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root / "E0_per_case.csv", [
                {"basename": "a", "dice": "80", "hd95_pool": "10"},
                {"basename": "b", "dice": "70", "hd95_pool": "20"},
            ])
            self._write(root / "seed0_per_case.csv", [
                {"basename": "b", "dice": "71", "hd95_pool": "19"},
                {"basename": "a", "dice": "81", "hd95_pool": "9"},
            ])
            with self.assertRaisesRegex(ValueError, "case order / membership differs"):
                merge_runs(root, root / "out.csv", seeds=(0,))

    def test_rejects_non_finite_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write(root / "E0_per_case.csv", [
                {"basename": "a", "dice": "80", "hd95_pool": "nan"},
            ])
            self._write(root / "seed0_per_case.csv", [
                {"basename": "a", "dice": "81", "hd95_pool": "9"},
            ])
            with self.assertRaisesRegex(ValueError, "non-finite"):
                merge_runs(root, root / "out.csv", seeds=(0,))


if __name__ == "__main__":
    unittest.main()
