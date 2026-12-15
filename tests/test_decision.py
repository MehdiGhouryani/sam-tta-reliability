import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from samtta_reliability.decision import (
    BenefitBounds,
    BenefitPolicy,
    EvidenceLimits,
    EvidenceObservation,
    decide_update,
    evidence_sufficient,
)


class DecisionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.evidence = EvidenceObservation(0.2, 0.1, 0.05)
        self.limits = EvidenceLimits(0.5, 0.2, 0.1)
        self.good = BenefitBounds(0.8, -0.2)

    def test_evidence_gate_passes_inside_limits(self):
        self.assertTrue(evidence_sufficient(self.evidence, self.limits))

    def test_evidence_gate_rejects_outside_support(self):
        bad = EvidenceObservation(0.8, 0.1, 0.05)
        self.assertFalse(evidence_sufficient(bad, self.limits))

    def test_evidence_only_arm(self):
        result = decide_update(
            evidence=self.evidence, evidence_limits=self.limits,
            use_evidence_gate=True, use_benefit_gate=False,
        )
        self.assertTrue(result.accepted)
        self.assertIsNone(result.benefit_passed)

    def test_benefit_only_arm(self):
        result = decide_update(
            benefit_bounds=self.good,
            use_evidence_gate=False, use_benefit_gate=True,
        )
        self.assertTrue(result.accepted)
        self.assertIsNone(result.evidence_passed)

    def test_full_method_rejects_when_evidence_fails(self):
        bad = EvidenceObservation(0.8, 0.1, 0.05)
        result = decide_update(
            evidence=bad, evidence_limits=self.limits,
            benefit_bounds=self.good,
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "evidence_insufficient")

    def test_full_method_rejects_when_benefit_not_certified(self):
        result = decide_update(
            evidence=self.evidence, evidence_limits=self.limits,
            benefit_bounds=BenefitBounds(-0.1, 0.3),
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "benefit_not_certified")

    def test_standard_tta_arm_commits_without_gates(self):
        result = decide_update(use_evidence_gate=False, use_benefit_gate=False)
        self.assertTrue(result.accepted)
        self.assertEqual(result.reason, "accepted")

    def test_missing_required_evidence_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "evidence and evidence_limits"):
            decide_update(use_evidence_gate=True, use_benefit_gate=False)

    def test_missing_benefit_bounds_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "benefit_bounds"):
            decide_update(use_evidence_gate=False, use_benefit_gate=True)


    def test_rejects_boolean_and_string_evidence_features(self):
        for observation in (
            EvidenceObservation(True, 0.1, 0.05),
            EvidenceObservation("0.2", 0.1, 0.05),
        ):
            with self.subTest(observation=observation):
                with self.assertRaisesRegex(TypeError, "numeric scalar"):
                    evidence_sufficient(observation, self.limits)

    def test_rejects_non_boolean_gate_switches(self):
        with self.assertRaisesRegex(TypeError, "gate switches"):
            decide_update(use_evidence_gate=1, use_benefit_gate=False)

    def test_rejects_boolean_benefit_bounds(self):
        with self.assertRaisesRegex(TypeError, "numeric scalar"):
            decide_update(
                benefit_bounds=BenefitBounds(True, 0.0),
                use_evidence_gate=False,
                use_benefit_gate=True,
            )

    def test_invalid_evidence_values_rejected(self):
        bad = EvidenceObservation(float("nan"), 0.1, 0.05)
        with self.assertRaisesRegex(ValueError, "finite and non-negative"):
            evidence_sufficient(bad, self.limits)


if __name__ == "__main__":
    unittest.main()
