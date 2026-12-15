import sys
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_track_b_smoke import _prepare_output_artifacts, _single_prompt_kind


class SmokeOutputSafetyTests(unittest.TestCase):

    def test_infers_single_prompt_kind(self):
        cases = [
            SimpleNamespace(prompt=SimpleNamespace(kind="box")),
            SimpleNamespace(prompt=SimpleNamespace(kind="box")),
        ]
        self.assertEqual(_single_prompt_kind(cases), "box")

    def test_rejects_mixed_prompt_kinds(self):
        cases = [
            SimpleNamespace(prompt=SimpleNamespace(kind="box")),
            SimpleNamespace(prompt=SimpleNamespace(kind="point")),
        ]
        with self.assertRaisesRegex(ValueError, "single prompt kind"):
            _single_prompt_kind(cases)

    def test_rejects_empty_manifest(self):
        with self.assertRaisesRegex(ValueError, "no cases"):
            _single_prompt_kind([])

    def test_refuses_to_overwrite_existing_artifacts_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / "cases.jsonl").write_text("previous-run\n", encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "choose a new --output"):
                _prepare_output_artifacts(output)

    def test_overwrite_removes_only_known_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            selected = output / "selected"
            selected.mkdir()
            (selected / "old.png").write_bytes(b"old")
            (output / "cases.jsonl").write_text("old\n", encoding="utf-8")
            unrelated = output / "notes.txt"
            unrelated.write_text("keep", encoding="utf-8")

            paths = _prepare_output_artifacts(output, overwrite=True)

            self.assertEqual(len(paths), 4)
            self.assertTrue(all(path.is_dir() for path in paths[:3]))
            self.assertFalse(paths[3].exists())
            self.assertEqual(list((output / "selected").iterdir()), [])
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
