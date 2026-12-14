import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_cvc_grouping import audit_mapping, sequence_for_frame_id


class AuditCVCGroupingTests(unittest.TestCase):
    def _write_mapping(self, path: Path, image_paths, mask_paths=None):
        if mask_paths is None:
            mask_paths = [f"mask/{Path(p).name}" for p in image_paths]
        fields = [
            "frame_id", "kind", "source_relative_path",
            "staged_relative_path", "source_sha256", "source_size_bytes",
        ]
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            for i, (img, mask) in enumerate(zip(image_paths, mask_paths), start=1):
                image_id = Path(img).stem.split("_")[-1]
                mask_id = Path(mask).stem.split("_")[-1]
                writer.writerow({
                    "frame_id": image_id, "kind": "image",
                    "source_relative_path": img,
                    "staged_relative_path": f"image/CVC-ColonDB_{image_id}.png",
                    "source_sha256": f"image-hash-{i}", "source_size_bytes": "100",
                })
                writer.writerow({
                    "frame_id": mask_id, "kind": "mask",
                    "source_relative_path": mask,
                    "staged_relative_path": f"mask/CVC-ColonDB_{mask_id}.png",
                    "source_sha256": f"mask-hash-{i}", "source_size_bytes": "50",
                })

    def test_documented_frame_ranges_map_known_ids(self):
        self.assertEqual(sequence_for_frame_id(50), 2)
        self.assertEqual(sequence_for_frame_id(67), 3)
        self.assertEqual(sequence_for_frame_id(112), 6)
        self.assertEqual(sequence_for_frame_id(171), 9)
        self.assertEqual(sequence_for_frame_id(321), 8)
        self.assertEqual(sequence_for_frame_id(380), 13)

    def test_frame_ids_outside_documented_release_are_unmapped(self):
        self.assertIsNone(sequence_for_frame_id(0))
        self.assertIsNone(sequence_for_frame_id(381))
        self.assertIsNone(sequence_for_frame_id("not-a-frame"))

    def test_flat_paths_can_still_be_grouped_by_documented_frame_ranges(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(path, ["50.png", "67.png", "112.png"])
            report = audit_mapping(path, expected_pairs=3)
            self.assertTrue(report["sequence_group_ids_verified"])
            self.assertEqual(report["sequence_group_counts"], {"2": 1, "3": 1, "6": 1})
            self.assertTrue(report["split_ready_for_video_sequence_disjoint_train_calibration_test"])
            self.assertFalse(report["patient_ids_verified"])

    def test_nested_directory_names_do_not_override_documented_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(
                path,
                ["folder_a/50.png", "folder_b/67.png"],
                ["folder_a/50.png", "folder_b/67.png"],
            )
            report = audit_mapping(path, expected_pairs=2)
            self.assertEqual(report["sequence_group_counts"], {"2": 1, "3": 1})

    def test_mismatched_image_mask_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(path, ["50.png", "67.png"], ["50.png", "99.png"])
            with self.assertRaisesRegex(ValueError, "do not align"):
                audit_mapping(path, expected_pairs=2)

    def test_duplicate_image_mask_pairs_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(path, ["50.png", "67.png"])
            content = path.read_text(encoding="utf-8")
            content = content.replace("image-hash-2", "image-hash-1")
            content = content.replace("mask-hash-2", "mask-hash-1")
            path.write_text(content, encoding="utf-8")
            report = audit_mapping(path, expected_pairs=2)
            self.assertEqual(report["n_exact_duplicate_image_mask_pair_groups"], 1)
            self.assertEqual(report["n_unique_image_mask_pair_hashes"], 1)

    def test_same_image_with_different_masks_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(path, ["50.png", "67.png"])
            content = path.read_text(encoding="utf-8").replace(
                "image-hash-2", "image-hash-1"
            )
            path.write_text(content, encoding="utf-8")
            report = audit_mapping(path, expected_pairs=2)
            self.assertEqual(report["n_same_image_different_mask_groups"], 1)

    def test_wrong_pair_count_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mapping.csv"
            self._write_mapping(path, ["50.png"])
            with self.assertRaisesRegex(ValueError, "expected 2 pairs"):
                audit_mapping(path, expected_pairs=2)


if __name__ == "__main__":
    unittest.main()
