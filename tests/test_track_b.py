import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.track_b import TrackBManifestDataset


class FakeImage:
    shape = (67, 101, 3)


class TrackBDatasetTests(unittest.TestCase):
    def write_manifest(self, root, *, width=101, height=67):
        record = {
            "case_id": "case-001",
            "image_path": "images/case-001.png",
            "image_size": {"width": width, "height": height},
            "group_id": "sequence-01",
            "prompt": {
                "kind": "box",
                "coordinates": [10, 5, 80, 60],
                "source": "human_prompt",
                "coordinate_space": "original_image_pixels",
            },
        }
        manifest = root / "track_b.jsonl"
        manifest.write_text(json.dumps(record) + "\n", encoding="utf-8")
        (root / "images").mkdir()
        (root / "images" / "case-001.png").write_bytes(b"image-stub")
        return manifest

    def test_loads_image_and_transforms_prompt_without_mask_reader(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = self.write_manifest(root)
            calls = []

            def image_loader(path):
                calls.append(path.name)
                return FakeImage()

            dataset = TrackBManifestDataset(
                manifest,
                root,
                image_loader=image_loader,
                image_transform=lambda image: "transformed-image",
                target_size=100,
            )
            item = dataset[0]

        self.assertEqual(calls, ["case-001.png"])
        self.assertEqual(item.case_id, "case-001")
        self.assertEqual(item.group_id, "sequence-01")
        self.assertEqual(item.image, "transformed-image")
        self.assertEqual(item.prompt_kind, "box")
        self.assertEqual(item.prompt_source, "human_prompt")
        self.assertAlmostEqual(item.prompt_coordinates[0], 10 * (100 / 101))
        self.assertAlmostEqual(item.prompt_coordinates[1], 5 * (66 / 67) + 17)

    def test_rejects_actual_image_size_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = self.write_manifest(root, width=100, height=67)
            dataset = TrackBManifestDataset(
                manifest,
                root,
                image_loader=lambda _: FakeImage(),
                image_transform=lambda image: image,
                target_size=100,
            )
            with self.assertRaisesRegex(ValueError, "dimensions mismatch"):
                dataset[0]


    def test_rejects_non_rgb_image_layout(self):
        class GrayImage:
            shape = (67, 101)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = self.write_manifest(root)
            dataset = TrackBManifestDataset(
                manifest,
                root,
                image_loader=lambda _: GrayImage(),
                image_transform=lambda image: image,
                target_size=100,
            )
            with self.assertRaisesRegex(ValueError, "HWC three-channel"):
                dataset[0]

    def test_rejects_missing_image_pixels(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = self.write_manifest(root)
            dataset = TrackBManifestDataset(
                manifest,
                root,
                image_loader=lambda _: None,
                image_transform=lambda image: image,
                target_size=100,
            )
            with self.assertRaisesRegex(ValueError, "invalid pixels"):
                dataset[0]


if __name__ == "__main__":
    unittest.main()
