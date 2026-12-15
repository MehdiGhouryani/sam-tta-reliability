import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.inference import PromptSpec
from samtta_reliability.prompts import transform_prompt_to_sam_canvas


class PromptTransformTests(unittest.TestCase):
    def test_transforms_box_to_resize_and_center_pad_coordinates(self):
        prompt = PromptSpec("box", (10.0, 5.0, 80.0, 60.0), "human_prompt")
        coords = transform_prompt_to_sam_canvas(prompt, (101, 67), 100)
        self.assertAlmostEqual(coords[0], 10 * (100 / 101))
        self.assertAlmostEqual(coords[1], 5 * (66 / 67) + 17)
        self.assertAlmostEqual(coords[2], 80 * (100 / 101))
        self.assertAlmostEqual(coords[3], 60 * (66 / 67) + 17)

    def test_transforms_point_to_sam_canvas(self):
        prompt = PromptSpec("point", (50.0, 30.0), "human_prompt")
        coords = transform_prompt_to_sam_canvas(prompt, (200, 100), 1024)
        self.assertEqual(coords, (256.0, 409.6))

    def test_rejects_prompt_outside_original_image(self):
        prompt = PromptSpec("box", (10.0, 5.0, 120.0, 60.0), "human_prompt")
        with self.assertRaisesRegex(ValueError, "exceed original image bounds"):
            transform_prompt_to_sam_canvas(prompt, (101, 67), 100)

    def test_rejects_invalid_image_size(self):
        prompt = PromptSpec("point", (10.0, 5.0), "human_prompt")
        with self.assertRaisesRegex(ValueError, "positive"):
            transform_prompt_to_sam_canvas(prompt, (0, 67), 100)


if __name__ == "__main__":
    unittest.main()
