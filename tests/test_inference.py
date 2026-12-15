import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.inference import (
    PromptSpec,
    load_unlabeled_manifest,
    validate_unlabeled_features,
    validate_unlabeled_record,
)


class MaskBlindInferenceTests(unittest.TestCase):
    def test_accepts_prompt_independent_box_case(self):
        case = validate_unlabeled_record({
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (10.0, 20.0, 80.0, 90.0), "frozen_train_only_proposer"),
        })
        self.assertEqual(case.case_id, "c001")
        self.assertEqual(case.group_id, "sequence-1")

    def test_rejects_ground_truth_mask_field(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0, 3.0, 4.0), "human_prompt"),
            "gt_mask": object(),
        }
        with self.assertRaisesRegex(ValueError, "forbidden fields"):
            validate_unlabeled_record(record)

    def test_rejects_nested_label_field(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("point", (1.0, 2.0), "human_prompt"),
            "metadata": {"label_path": "private/mask.png"},
        }
        with self.assertRaisesRegex(ValueError, "metadata.label_path"):
            validate_unlabeled_record(record)

    def test_rejects_gt_derived_prompt(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0, 3.0, 4.0), "oracle_box", True),
        }
        with self.assertRaisesRegex(ValueError, "not be derived"):
            validate_unlabeled_record(record)

    def test_rejects_missing_prompt_provenance(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("point", (1.0, 2.0), ""),
        }
        with self.assertRaisesRegex(ValueError, "source must be recorded"):
            validate_unlabeled_record(record)

    def test_rejects_invalid_prompt_shape(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0), "human_prompt"),
        }
        with self.assertRaisesRegex(ValueError, "requires 4 coordinates"):
            validate_unlabeled_record(record)


    def test_requires_group_id(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "prompt": PromptSpec("point", (1.0, 2.0), "human_prompt"),
        }
        with self.assertRaisesRegex(ValueError, "group_id is required"):
            validate_unlabeled_record(record)

    def test_rejects_nonfinite_prompt_coordinates(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("point", (float("nan"), 2.0), "human_prompt"),
        }
        with self.assertRaisesRegex(ValueError, "coordinates must be finite"):
            validate_unlabeled_record(record)


    def test_rejects_indirect_mask_path_field(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0, 3.0, 4.0), "human_prompt"),
            "metadata": {"gt_mask_path": "private/mask.png"},
        }
        with self.assertRaisesRegex(ValueError, "metadata.gt_mask_path"):
            validate_unlabeled_record(record)

    def test_rejects_oracle_prompt_source_even_without_flag(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0, 3.0, 4.0), "oracle_box"),
        }
        with self.assertRaisesRegex(ValueError, "not be derived"):
            validate_unlabeled_record(record)


    def test_rejects_gt_box_source_alias(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("box", (1.0, 2.0, 3.0, 4.0), "gt_box"),
        }
        with self.assertRaisesRegex(ValueError, "not be derived"):
            validate_unlabeled_record(record)


    def test_accepts_scalar_mask_derived_prediction_features(self):
        features = validate_unlabeled_features({
            "mask_disagreement": 0.12,
            "pred_mask_entropy": 0.31,
            "predicted_iou": 0.87,
        })
        self.assertEqual(features["mask_disagreement"], 0.12)

    def test_rejects_gt_target_and_oracle_feature_names(self):
        for key in ("gt_mask_area", "gt_dice", "target_dice", "oracle_iou"):
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "forbidden field"):
                    validate_unlabeled_features({key: 0.5})

    def test_rejects_non_scalar_or_nonfinite_features(self):
        with self.assertRaisesRegex(TypeError, "numeric scalar"):
            validate_unlabeled_features({"uncertainty": [0.1, 0.2]})
        with self.assertRaisesRegex(ValueError, "must be finite"):
            validate_unlabeled_features({"uncertainty": float("inf")})


    def test_loads_track_b_manifest_without_label_fields(self):
        record = {
            "case_id": "case-001",
            "image_path": "images/case-001.png",
            "image_size": {"width": 100, "height": 100},
            "group_id": "video-01",
            "prompt": {
                "kind": "box",
                "coordinates": [10, 12, 80, 90],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "track_b.jsonl"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            cases = load_unlabeled_manifest(path)
        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0].case_id, "case-001")
        self.assertEqual(cases[0].image, "images/case-001.png")
        self.assertEqual(cases[0].group_id, "video-01")

    def test_track_b_manifest_rejects_ground_truth_path(self):
        record = {
            "case_id": "case-001",
            "image_path": "images/case-001.png",
            "image_size": {"width": 100, "height": 100},
            "group_id": "video-01",
            "gt_mask_path": "labels/case-001.png",
            "prompt": {
                "kind": "box",
                "coordinates": [10, 12, 80, 90],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "track_b.jsonl"
            path.write_text(json.dumps(record) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "forbidden fields"):
                load_unlabeled_manifest(path)

    def test_track_b_manifest_rejects_duplicate_case_ids(self):
        record = {
            "case_id": "case-001",
            "image_path": "images/case-001.png",
            "image_size": {"width": 100, "height": 100},
            "group_id": "video-01",
            "prompt": {
                "kind": "point",
                "coordinates": [10, 12],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "track_b.jsonl"
            path.write_text(
                json.dumps(record) + "\n" + json.dumps(record) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "duplicate case_id"):
                load_unlabeled_manifest(path)


    def test_track_b_manifest_rejects_parent_path(self):
        record = {
            "case_id": "case-001",
            "image_path": "../private/image.png",
            "image_size": {"width": 100, "height": 100},
            "group_id": "video-01",
            "prompt": {
                "kind": "point",
                "coordinates": [10, 12],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "track_b.jsonl"
            path.write_text(json.dumps(record) + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "safe relative POSIX path"):
                load_unlabeled_manifest(path)

    def test_track_b_manifest_rejects_prompt_outside_image(self):
        record = {
            "case_id": "case-001",
            "image_path": "images/case-001.png",
            "image_size": {"width": 100, "height": 100},
            "group_id": "video-01",
            "prompt": {
                "kind": "box",
                "coordinates": [10, 12, 120, 90],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "track_b.jsonl"
            path.write_text(json.dumps(record) + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exceed original image bounds"):
                load_unlabeled_manifest(path)

    def test_prompt_box_geometry_must_be_valid(self):
        with self.assertRaisesRegex(ValueError, "x1 < x2"):
            PromptSpec("box", (20.0, 10.0, 5.0, 40.0), "human_prompt").validate()

    def test_rejects_unknown_prompt_kind(self):
        record = {
            "case_id": "c001",
            "image": object(),
            "group_id": "sequence-1",
            "prompt": PromptSpec("mask", (1.0,), "human_prompt"),
        }
        with self.assertRaisesRegex(ValueError, "prompt kind"):
            validate_unlabeled_record(record)


if __name__ == "__main__":
    unittest.main()
