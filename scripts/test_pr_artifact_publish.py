#!/usr/bin/env python3
"""Tests for scripts/pr_artifact_publish.py."""

from __future__ import annotations

import io
import contextlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr_artifact_publish  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BODY_FILE = str(ROOT / "docs/factory/pr-artifacts-example.md")
PR_URL = "https://github.com/sjefsharp/the-a-team/pull/123"


class PrArtifactPublishTests(unittest.TestCase):
    def assert_error(self, argv: list[str], substring: str) -> None:
        with self.assertRaises((ValueError, FileNotFoundError)):
            pr_artifact_publish.build_publish_command(
                pr_artifact_publish.parse_args(argv)
            )

    def test_valid_command_default_head_commit(self) -> None:
        command = pr_artifact_publish.build_publish_command(
            pr_artifact_publish.parse_args(
                ["--pr-url", PR_URL, "--name", "item-12-verification", "--body-file", BODY_FILE]
            )
        )
        self.assertEqual(
            command,
            [
                "gh",
                "pr-artifact",
                "publish",
                PR_URL,
                "--name",
                "item-12-verification",
                "--body-file",
                BODY_FILE,
            ],
        )
        self.assertNotIn("--commit", command)

    def test_valid_command_with_commit(self) -> None:
        command = pr_artifact_publish.build_publish_command(
            pr_artifact_publish.parse_args(
                [
                    "--pr-url",
                    PR_URL,
                    "--name",
                    "item-12-verification",
                    "--body-file",
                    BODY_FILE,
                    "--commit",
                    "abc123",
                ]
            )
        )
        self.assertEqual(command[-2:], ["--commit", "abc123"])

    def test_valid_command_with_attachments(self) -> None:
        attach1 = str(ROOT / "docs/factory/pr-artifacts-report.md")
        attach2 = str(ROOT / "docs/factory/PR-ARTIFACTS.md")
        command = pr_artifact_publish.build_publish_command(
            pr_artifact_publish.parse_args(
                [
                    "--pr-url",
                    PR_URL,
                    "--name",
                    "item-12-verification",
                    "--body-file",
                    BODY_FILE,
                    "--attach",
                    attach1,
                    "--attach",
                    attach2,
                ]
            )
        )
        self.assertEqual(command[8:10], ["--attach", attach1])
        self.assertEqual(command[-2:], ["--attach", attach2])

    def test_invalid_pr_url_fails(self) -> None:
        self.assert_error(
            ["--pr-url", "https://example.com/pull/123", "--name", "n", "--body-file", BODY_FILE],
            "invalid PR URL",
        )
        self.assert_error(
            ["--pr-url", "https://github.com/sjefsharp/the-a-team/issues/123", "--name", "n", "--body-file", BODY_FILE],
            "invalid PR URL",
        )

    def test_missing_body_file_fails(self) -> None:
        self.assert_error(
            ["--pr-url", PR_URL, "--name", "n", "--body-file", "docs/factory/nonexistent.md"],
            "body file not found",
        )

    def test_missing_attachment_fails(self) -> None:
        self.assert_error(
            ["--pr-url", PR_URL, "--name", "n", "--body-file", BODY_FILE, "--attach", "nonexistent.png"],
            "attachment not found",
        )

    def test_dry_run_prints_command(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = pr_artifact_publish.main(
                ["--dry-run", "--pr-url", PR_URL, "--name", "n", "--body-file", BODY_FILE]
            )
        self.assertEqual(code, 0)
        self.assertIn("gh pr-artifact publish", out.getvalue())
        self.assertIn("--body-file", out.getvalue())


if __name__ == "__main__":
    unittest.main()