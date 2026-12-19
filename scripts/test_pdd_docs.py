#!/usr/bin/env python3
"""Tests for the Proof-Driven Development validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdd_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class PDDValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/pdd-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in pdd_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(pdd_docs.validate_example(ROOT), [])

    def test_missing_pdd_id_fails(self) -> None:
        text = self.base().replace("PDD ID: PDD-001", "PDD ID:")
        self.assert_error(text, "PDD ID is required")

    def test_invalid_pdd_id_fails(self) -> None:
        text = self.base().replace("PDD ID: PDD-001", "PDD ID: PDD-1")
        self.assert_error(text, "PDD ID must be PDD-###")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_evaluated_status_passes(self) -> None:
        text = self.base().replace("Status: draft", "Status: evaluated")
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_adopted_status_passes(self) -> None:
        text = self.base().replace("Status: draft", "Status: adopted")
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_rejected_status_passes(self) -> None:
        text = self.base().replace("Status: draft", "Status: rejected")
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_review_evidence_in_proof_ids_passes(self) -> None:
        text = self.base().replace("Proof/Test IDs: TEST-003", "Proof/Test IDs: REVIEW-004")
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_run_evidence_in_proof_ids_passes(self) -> None:
        text = self.base().replace("Proof/Test IDs: TEST-003", "Proof/Test IDs: RUN-005")
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_missing_trigger_fails(self) -> None:
        text = self.base().replace("Trigger: acceptance-chain ordering invariant must hold under retries", "Trigger:")
        self.assert_error(text, "Trigger must not be empty")

    def test_overclaimed_conclusion_fails(self) -> None:
        text = self.base().replace(
            "Conclusion: property test passes for generated inputs; it does not prove deployment or UI behavior.",
            "Conclusion: the order function is proven correct.",
        )
        self.assert_error(text, "conclusion must not claim 'proven'")

    def test_mixed_proven_conclusion_fails(self) -> None:
        text = self.base().replace(
            "Conclusion: property test passes for generated inputs; it does not prove deployment or UI behavior.",
            "Conclusion: UI behavior is not proven; the entire system is proven correct.",
        )
        self.assert_error(text, "conclusion must not claim 'proven'")

    def test_disclaimer_before_proven_passes(self) -> None:
        text = self.base().replace(
            "Conclusion: property test passes for generated inputs; it does not prove deployment or UI behavior.",
            "Conclusion: general correctness is not proven; only generated inputs were checked.",
        )
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_disclaimed_proven_conclusion_passes(self) -> None:
        text = self.base().replace(
            "Conclusion: property test passes for generated inputs; it does not prove deployment or UI behavior.",
            "Conclusion: general correctness is not proven; only generated inputs were checked.",
        )
        self.assertEqual(pdd_docs.validate_spec(text), [])

    def test_missing_test_ids_fails(self) -> None:
        text = self.base().replace("Proof/Test IDs: TEST-003", "Proof/Test IDs:")
        self.assert_error(text, "Proof/Test IDs must include at least one")

    def test_missing_evidence_fails(self) -> None:
        text = self.base().replace("Evidence: TEST-003, REVIEW-004", "Evidence:")
        self.assert_error(text, "Evidence must include at least one TEST-###/REVIEW-###/OBS-###/RUN-###")


if __name__ == "__main__":
    unittest.main()