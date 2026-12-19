#!/usr/bin/env python3
"""Tests for the Independent Verification validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent_verification_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class IndependentVerificationValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/independent-verification-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in independent_verification_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(independent_verification_docs.validate_example(ROOT), [])

    def test_missing_review_route_fails(self) -> None:
        text = self.base().replace(
            "Review Route: implementer != reviewer; high-risk changes need human approval",
            "Review Route:",
        )
        self.assert_error(text, "Review Route must not be empty")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_approved_document_status_passes(self) -> None:
        text = self.base().replace("Status: draft", "Status: approved")
        self.assertEqual(independent_verification_docs.validate_spec(text), [])

    def test_superseded_document_status_passes(self) -> None:
        text = self.base().replace("Status: draft", "Status: superseded")
        self.assertEqual(independent_verification_docs.validate_spec(text), [])

    def test_evidence_draft_status_fails(self) -> None:
        text = self.base().replace(
            "| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
            "| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | draft | unittest |",
        )
        self.assert_error(text, "evidence Status must be one of")

    def test_missing_quality_gates_fails(self) -> None:
        text = self.base().replace("Quality Gates: build, unit/validation tests, lint, communication, security, agents, doc drift", "Quality Gates:")
        self.assert_error(text, "Quality Gates must not be empty")

    def test_duplicate_gate_fails(self) -> None:
        text = self.base().replace(
            "| Unit/validation tests | scripts/test_*.py | unittest | yes | test output | CI |",
            "| Build/compile | scripts/test_*.py | unittest | yes | test output | CI |",
        )
        self.assert_error(text, "duplicate gate(s): Build/compile")

    def test_missing_evidence_source_fails(self) -> None:
        text = self.base().replace(
            "| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
            "| TEST-001 | unit test | | spec acceptance | pass | unittest |",
        )
        self.assert_error(text, "row: Source must not be empty")

    def test_invalid_evidence_id_fails(self) -> None:
        text = self.base().replace(
            "| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
            "| TEST-1 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
        )
        self.assert_error(text, "evidence ID must be TEST-###/REVIEW-###/OBS-###/RUN-###: TEST-1")

    def test_duplicate_evidence_id_fails(self) -> None:
        text = self.base().replace(
            "| REVIEW-001 | independent review | PR #43 thread resolution | spec change | resolved | reviewer |",
            "| TEST-001 | independent review | PR #43 thread resolution | spec change | resolved | reviewer |",
        )
        self.assert_error(text, "duplicate evidence ID: TEST-001")

    def test_missing_gate_matrix_fails(self) -> None:
        text = self.base().replace(
            "| Gate | Scope | Tool/Check | Required | Evidence | Approver |",
            "| Missing |",
        )
        self.assert_error(text, "missing table with columns")

    def test_missing_evidence_schema_fails(self) -> None:
        text = self.base().replace(
            "| Evidence ID | Type | Source | Linked To | Status | Validator |",
            "| Missing |",
        )
        self.assert_error(text, "missing table with columns")


if __name__ == "__main__":
    unittest.main()