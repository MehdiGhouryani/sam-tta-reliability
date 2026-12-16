import sys
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_track_b_smoke import (
    PINNED_UPSTREAM, _file_sha256, _prepare_output_artifacts,
    _resolve_upstream_config, _single_prompt_kind, _verify_upstream,
)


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


class SmokePreflightTests(unittest.TestCase):
    def test_config_accepts_absolute_or_upstream_relative_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "configs" / "config.py"
            config.parent.mkdir()
            config.touch()
            self.assertEqual(_resolve_upstream_config(root, str(config)), "configs/config.py")
            self.assertEqual(_resolve_upstream_config(root, "configs/config.py"), "configs/config.py")

    def test_config_rejects_outside_checkout_and_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for config in ("../outside.py", "missing.py"):
                with self.assertRaises(ValueError):
                    _resolve_upstream_config(root, config)

    @patch("scripts.run_track_b_smoke.subprocess.check_output")
    def test_revision_and_clean_tracked_files_required(self, git):
        git.side_effect = [PINNED_UPSTREAM + "\n", ""]
        self.assertEqual(_verify_upstream(Path(".")), PINNED_UPSTREAM)
        git.side_effect = ["bad"]
        with self.assertRaisesRegex(ValueError, "unexpected upstream revision"):
            _verify_upstream(Path("."))
        git.side_effect = [PINNED_UPSTREAM, " M model.py"]
        with self.assertRaisesRegex(ValueError, "local changes"):
            _verify_upstream(Path("."))
        git.side_effect = subprocess.CalledProcessError(128, "git")
        with self.assertRaisesRegex(ValueError, "cannot verify"):
            _verify_upstream(Path("."))

    def test_checkpoint_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            weight = Path(directory) / "weights"
            weight.write_bytes(b"abc")
            self.assertEqual(
                _file_sha256(weight),
                "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            )


if __name__ == "__main__":
    unittest.main()
