#!/usr/bin/env python3
"""Tests for scripts/agent_evaluation_docs.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_evaluation_docs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REPORT = "docs/factory/agent-evaluation-report.md"


class AgentEvaluationValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/agent-evaluation-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in agent_evaluation_docs.validate_spec(text, repo=ROOT)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(agent_evaluation_docs.validate_example(ROOT), [])

    def test_missing_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version:")
        self.assert_error(text, "Version is required")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch: latest")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_missing_field_fails(self) -> None:
        text = self.base().replace(
            "Metrics: check runtime seconds, unit test pass/fail counts, unresolved PR threads (target 0), capability covered/gap/future counts, duplicate IDs and duplicate (type,name) pairs (target none), doc-drift candidates dispositioned, hooks doctor clean per profile, PR count/review time",
            "Metrics:",
        )
        self.assert_error(text, "Metrics must not be empty")

    def test_missing_section_fails(self) -> None:
        text = self.base().replace("\n## Metrics\n", "\n")
        self.assert_error(text, "missing section: ## Metrics")

    def test_empty_section_fails(self) -> None:
        text = self.base().replace(
            "\n## Review gate\n\nOne PR per item, independent subagent validation before checkoff, all CI green, zero unresolved threads, then merge. Human review for evaluation scope or runtime changes.\n",
            "\n## Review gate\n\n",
        )
        self.assert_error(text, "## Review gate must not be empty")

    def test_missing_sample_report_fails(self) -> None:
        text = self.base().replace(REPORT, "docs/factory/nonexistent-report.md")
        self.assert_error(text, "sample report not found: docs/factory/nonexistent-report.md")


if __name__ == "__main__":
    unittest.main()