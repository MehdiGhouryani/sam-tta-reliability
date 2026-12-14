import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.inference import PromptSpec, validate_unlabeled_record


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
