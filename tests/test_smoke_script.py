import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_track_b_smoke import _prepare_output_artifacts


class SmokeOutputSafetyTests(unittest.TestCase):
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
            self.assertTrue(all(path.exists() for path in paths))
            self.assertEqual(list((output / "selected").iterdir()), [])
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep")
            self.assertEqual(paths[3].read_text(encoding="utf-8") if paths[3].is_file() else "", "")


if __name__ == "__main__":
    unittest.main()
