import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import samtta_reliability as package


class PackageApiTests(unittest.TestCase):
    def test_public_api_exports_core_controller_functions(self):
        for name in (
            "CandidateEvaluation",
            "PredictionOutcome",
            "PreparedTrackBCase",
            "TrackBManifestDataset",
            "StateStore",
            "capture_state",
            "restore_state",
            "run_pinned_samtta_case",
            "run_prediction_trial",
            "run_trial",
            "load_unlabeled_manifest",
            "validate_unlabeled_features",
            "transform_prompt_to_sam_canvas",
            "build_prediction_features",
            "build_samtta_state_registry",
            "run_samtta_prediction_trial",
            "run_samtta_trial",
            "update_w_max",
            "decide_update",
        ):
            with self.subTest(name=name):
                self.assertTrue(callable(getattr(package, name)))


if __name__ == "__main__":
    unittest.main()
