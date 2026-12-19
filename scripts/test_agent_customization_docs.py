#!/usr/bin/env python3
"""Tests for the Agent Customization Architecture validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agent_customization_docs  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]


class AgentCustomizationValidatorTests(unittest.TestCase):
    def base(self) -> str:
        return (ROOT / "docs/factory/agent-customization-example.md").read_text(encoding="utf-8")

    def assert_error(self, text: str, substring: str) -> None:
        self.assertTrue(
            any(substring in error for error in agent_customization_docs.validate_spec(text)),
            msg=substring,
        )

    def test_valid_example_passes(self) -> None:
        self.assertEqual(agent_customization_docs.validate_example(ROOT), [])

    def test_missing_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version:")
        self.assert_error(text, "Version is required")

    def test_invalid_version_fails(self) -> None:
        text = self.base().replace("Version: 0.1.0", "Version: latest")
        self.assert_error(text, "Version must be major.minor.patch: latest")

    def test_invalid_status_fails(self) -> None:
        text = self.base().replace("Status: draft", "Status: final")
        self.assert_error(text, "Status must be one of")

    def test_missing_migration_path_field_fails(self) -> None:
        text = self.base().replace("Migration Path: retired customizations record consumers and replacement before removal; deprecation allows one review cycle unless security requires immediate removal", "Migration Path:")
        self.assert_error(text, "Migration Path must not be empty")

    def test_duplicate_id_fails(self) -> None:
        text = self.base().replace(
            "| skill:factory-docs-validator | Factory docs validator skill | skill | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
            "| profile:default | Factory docs validator skill | skill | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
        )
        self.assert_error(text, "duplicate id(s): profile:default")

    def test_duplicate_type_and_name_fails(self) -> None:
        text = self.base().replace(
            "| skill:factory-docs-validator | Factory docs validator skill | skill | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
            "| skill:factory-docs-validator | Default Hermes profile | profile | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
        )
        self.assert_error(text, "duplicate customization (type, name): ('profile', 'Default Hermes profile')")

    def test_invalid_type_fails(self) -> None:
        text = self.base().replace(
            "| profile:default | Default Hermes profile | profile | 1.0.0 | adopted | factory-owner | All sessions | Loads default skills/plugins/cron/memories | None (baseline) |",
            "| profile:default | Default Hermes profile | plugin | 1.0.0 | adopted | factory-owner | All sessions | Loads default skills/plugins/cron/memories | None (baseline) |",
        )
        self.assert_error(text, "type must be one of")

    def test_invalid_row_version_fails(self) -> None:
        text = self.base().replace(
            "| skill:factory-docs-validator | Factory docs validator skill | skill | 1.0.0 | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
            "| skill:factory-docs-validator | Factory docs validator skill | skill | latest | adopted | factory-owner | Adding a docs validator for an execution-plan item | Loaded only when relevant via skill_view | None |",
        )
        self.assert_error(text, "customization skill:factory-docs-validator: Version must be major.minor.patch: latest")

    def test_missing_row_migration_path_fails(self) -> None:
        text = self.base().replace(
            "| profile:default | Default Hermes profile | profile | 1.0.0 | adopted | factory-owner | All sessions | Loads default skills/plugins/cron/memories | None (baseline) |",
            "| profile:default | Default Hermes profile | profile | 1.0.0 | adopted | factory-owner | All sessions | Loads default skills/plugins/cron/memories | |",
        )
        self.assert_error(text, "customization profile:default: Migration Path must not be empty")


if __name__ == "__main__":
    unittest.main()