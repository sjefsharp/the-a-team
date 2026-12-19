#!/usr/bin/env python3
"""Tests for the Visual PR Description validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_descriptions_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class PRDescriptionsValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/pr-description-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in pr_descriptions_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(pr_descriptions_docs.validate_example(ROOT), [])

    def test_missing_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version:")
        self.assert_error(text, "missing metadata: Version")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch")

    def test_missing_template_policy_fails(self) -> None:
        text = self.base().replace(
            "Template Policy: Add PR-DESCRIPTIONS.md template; keep the existing compliance checklist.",
            "Template Policy:",
        )
        self.assert_error(text, "Template Policy must not be empty")

    def test_missing_summary_fails(self) -> None:
        text = self.base().replace("## Summary\nAdd a concise", "## Summary Removed\nAdd a concise")
        self.assert_error(text, "missing section: ## Summary")

    def test_empty_summary_fails(self) -> None:
        text = self.base().replace(
            "## Summary\nAdd a concise visual-first PR description template and example, linked to PR artifacts and independent verification evidence.",
            "## Summary\n",
        )
        self.assert_error(text, "## Summary must not be empty")

    def test_empty_change_impact_fails(self) -> None:
        text = self.base().replace(
            "## Change Impact\nAdds `docs/factory/PR-DESCRIPTIONS.md`, an example, validator, tests, Make target, CI check, manifest/drift entries, and README/OPERATING-MODEL pointers.",
            "## Change Impact\n",
        )
        self.assert_error(text, "## Change Impact must not be empty")

    def test_missing_rollback_fails(self) -> None:
        text = self.base().replace("## Rollback Options\nRevert this PR;", "## Rollback Options Removed\nRevert this PR;")
        self.assert_error(text, "missing section: ## Rollback Options")

    def test_missing_visual_impact_fails(self) -> None:
        text = self.base().replace("## Visual Impact\nNone for the factory", "## Visual Impact Removed\nNone for the factory")
        self.assert_error(text, "missing section: ## Visual Impact")

    def test_missing_compliance_note_fails(self) -> None:
        text = self.base().replace(
            "Existing compliance checklist retained.",
            "No checklist note.",
        )
        self.assert_error(text, "must state that the existing compliance checklist is retained")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")


if __name__ == "__main__":
    unittest.main()