#!/usr/bin/env python3
"""Tests for the Pull Request Artifacts validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_artifacts_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class PRArtifactsValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/pr-artifacts-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in pr_artifacts_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(pr_artifacts_docs.validate_example(ROOT), [])

    def test_missing_artifact_policy_fails(self) -> None:
        text = self.base().replace(
            "Artifact Policy: GitHub PR Artifacts (public preview) via `gh-pr-artifact`; CI workflow logs and validator outputs remain supporting artifacts; no screenshots or visual diffs by default",
            "Artifact Policy:",
        )
        self.assert_error(text, "Artifact Policy must not be empty")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_missing_evidence_schema_fails(self) -> None:
        text = self.base().replace(
            "Evidence Schema: evidence ID, type, source, linked to, status, validator",
            "Evidence Schema:",
        )
        self.assert_error(text, "Evidence Schema must not be empty")

    def test_duplicate_artifact_fails(self) -> None:
        text = self.base().replace(
            "| Product engineering report | `scripts/product_engineering_docs.py` via `product-engineering-check` | workflow artifact/log | no secrets | TEST-002 |",
            "| Check/log output | GitHub Actions workflow runs | retained per repository retention | no secrets | RUN-001 |",
        )
        self.assert_error(text, "duplicate artifact(s): Check/log output")

    def test_missing_source_fails(self) -> None:
        text = self.base().replace(
            "| Spec validation report | `scripts/spec_docs.py` via `spec-check` | workflow artifact/log | no secrets | TEST-001 |",
            "| Spec validation report | | workflow artifact/log | no secrets | TEST-001 |",
        )
        self.assert_error(text, "row: Source must not be empty")

    def test_invalid_evidence_id_fails(self) -> None:
        text = self.base().replace(
            "| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
            "| TEST-1 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |",
        )
        self.assert_error(text, "evidence ID must be TEST-###/REVIEW-###/OBS-###/RUN-###: TEST-1")

    def test_undefined_evidence_reference_fails(self) -> None:
        text = self.base().replace(
            "| Check/log output | GitHub Actions workflow runs | retained per repository retention | no secrets | RUN-001 |",
            "| Check/log output | GitHub Actions workflow runs | retained per repository retention | no secrets | RUN-999 |",
        )
        self.assert_error(text, "artifact row: undeclared evidence ID(s): RUN-999")

    def test_duplicate_evidence_id_fails(self) -> None:
        text = self.base().replace(
            "| RUN-001 | CI check run | spec-check workflow | PR #43 | success | CI |",
            "| TEST-001 | CI check run | spec-check workflow | PR #43 | success | CI |",
        )
        self.assert_error(text, "duplicate evidence id(s): TEST-001")

    def test_missing_gate_matrix_fails(self) -> None:
        text = self.base().replace(
            "| Artifact | Source | Lifecycle | Privacy | Evidence IDs |",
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