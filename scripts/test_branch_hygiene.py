#!/usr/bin/env python3
"""Tests for branch hygiene guardrails."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any

from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parent
import sys

sys.path.insert(0, str(SCRIPTS))
import branch_hygiene  # noqa: E402


class BranchHygieneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        self.repo.mkdir()
        subprocess = __import__("subprocess")
        self.subprocess = subprocess
        self.subprocess.run(
            ["git", "-C", str(self.repo), "init", "-q", "-b", "main"],
            check=True,
            text=True,
            capture_output=True,
        )
        self.subprocess.run(
            ["git", "-C", str(self.repo), "config", "user.email", "test@example.com"],
            check=True,
            text=True,
            capture_output=True,
        )
        self.subprocess.run(
            ["git", "-C", str(self.repo), "config", "user.name", "Test User"],
            check=True,
            text=True,
            capture_output=True,
        )
        (self.repo / "README.md").write_text("# test\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        return self.subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True,
            text=True,
            capture_output=True,
        ).stdout

    def test_remote_classification(self) -> None:
        base = {"state": "MERGED", "headRefName": "feat/done", "headRefOid": "abc"}
        cases = [
            {
                "name": "missing ok",
                "exists": False,
                "oid": None,
                "child": False,
                "status": "ok",
                "reason": "already absent",
            },
            {
                "name": "present no child error",
                "exists": True,
                "oid": "abc",
                "child": False,
                "status": "error",
                "reason": "still exists",
            },
            {
                "name": "present child warn",
                "exists": True,
                "oid": "abc",
                "child": True,
                "status": "warn",
                "reason": "child PR",
            },
            {
                "name": "advanced error",
                "exists": True,
                "oid": "def",
                "child": False,
                "status": "error",
                "reason": "advanced after merge",
            },
        ]
        for case in cases:
            with self.subTest(name=case["name"]):
                status, reason = branch_hygiene._classify_remote(
                    base,
                    branch_exists=case["exists"],
                    branch_oid=case["oid"],
                    child_open=case["child"],
                )
                self.assertEqual(status, case["status"])
                self.assertIn(case["reason"], reason)

    def test_remote_skips_non_merged(self) -> None:
        status, reason = branch_hygiene._classify_remote(
            {"state": "OPEN", "headRefName": "feat/open", "headRefOid": "abc"},
            branch_exists=True,
            branch_oid="abc",
            child_open=False,
        )
        self.assertEqual(status, "skip")

    def test_local_current_not_main_error(self) -> None:
        self.git("checkout", "-q", "-b", "feat/work")
        with patch.object(branch_hygiene, "_open_prs", return_value=[]):
            result = branch_hygiene.check_local(self.repo)
        self.assertFalse(result["ok"])
        self.assertTrue(any("current branch is not main" in e for e in result["errors"]))

    def test_local_stale_and_active(self) -> None:
        self.git("checkout", "-q", "-b", "feat/stale")
        (self.repo / "stale.txt").write_text("stale\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "stale work")
        self.git("checkout", "-q", "main")
        self.git("merge", "--no-ff", "-qm", "merge stale", "feat/stale")

        self.git("checkout", "-q", "-b", "feat/active")
        (self.repo / "active.txt").write_text("active\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "active work")
        self.git("checkout", "-q", "main")

        with patch.object(
            branch_hygiene,
            "_open_prs",
            return_value=[{"headRefName": "feat/active"}],
        ):
            result = branch_hygiene.check_local(self.repo)
        self.assertFalse(result["ok"])
        self.assertTrue(any("stale merged local branch" in e for e in result["errors"]))
        statuses = {r["branch"]: r["status"] for r in result["results"]}
        self.assertEqual(statuses.get("feat/active"), "skip")


if __name__ == "__main__":
    unittest.main()