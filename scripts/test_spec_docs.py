#!/usr/bin/env python3
"""Tests for the specification validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class SpecValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/spec-example.md").read_text(encoding="utf-8")

    def test_valid_example_passes(self) -> None:
        self.assertEqual(spec_docs.validate_example(ROOT), [])

    def test_latest_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assertTrue(any("Version must be" in error for error in spec_docs.validate_spec(text)))

    def test_missing_requirement_metadata_fails(self) -> None:
        text = self.base().replace("Requirements: FR-001, NFR-001", "Requirements: none")
        self.assertTrue(
            any("Requirements must include" in error for error in spec_docs.validate_spec(text))
        )

    def test_acceptance_mapping_missing_evidence_fails(self) -> None:
        old = (
            "| Login and logout | FR-001, FR-002 | AC-001, AC-002, AC-004 | "
            "TEST-001, REVIEW-001 | draft |"
        )
        new = (
            "| Login and logout | FR-001, FR-002 | AC-001, AC-002, AC-004 | "
            "  | draft |"
        )
        text = self.base().replace(old, new)
        self.assertTrue(
            any("missing TEST-###/REVIEW-###/OBS-###/RUN-###" in error for error in spec_docs.validate_spec(text))
        )

    def test_change_history_invalid_version_fails(self) -> None:
        old = "| 0.1.0 | 2026-12-19 | Initial specification | Baseline for pilot | TEST-001 |"
        new = "| latest | 2026-12-19 | Initial specification | Baseline for pilot | TEST-001 |"
        text = self.base().replace(old, new)
        self.assertTrue(
            any("change-history version" in error for error in spec_docs.validate_spec(text))
        )

    def test_change_history_missing_evidence_fails(self) -> None:
        old = "| 0.1.0 | 2026-12-19 | Initial specification | Baseline for pilot | TEST-001 |"
        new = "| 0.1.0 | 2026-12-19 | Initial specification | Baseline for pilot |  |"
        text = self.base().replace(old, new)
        self.assertTrue(
            any("change-history row: missing" in error for error in spec_docs.validate_spec(text))
        )


if __name__ == "__main__":
    unittest.main()