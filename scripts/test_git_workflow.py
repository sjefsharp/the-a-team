#!/usr/bin/env python3
"""Tests for the Git workflow guardrails."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import git_workflow  # noqa: E402


class GitWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test User")
        (self.repo / "README.md").write_text("# test\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True,
            text=True,
            capture_output=True,
        ).stdout

    def test_check_local_clean_main(self) -> None:
        result = git_workflow.check_local(self.repo)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["current_branch"], "main")

    def test_check_local_dirty_main(self) -> None:
        (self.repo / "dirty.txt").write_text("dirty\n", encoding="utf-8")
        result = git_workflow.check_local(self.repo)
        self.assertFalse(result["ok"])
        self.assertTrue(any("dirty" in error for error in result["errors"]))

    def test_check_local_nonstandard_branch(self) -> None:
        self.git("checkout", "-q", "-b", "not-a-conventional-branch")
        result = git_workflow.check_local(self.repo)
        self.assertFalse(result["ok"])
        self.assertTrue(any("non-standard local branch" in error for error in result["errors"]))

    def test_check_pr_valid_branch(self) -> None:
        self.git("checkout", "-q", "-b", "feat/git-workflow")
        result = git_workflow.check_pr(self.repo)
        self.assertTrue(result["ok"], result["errors"])

    def test_check_pr_invalid_branch(self) -> None:
        self.git("checkout", "-q", "-b", "invalid-branch")
        result = git_workflow.check_pr(self.repo)
        self.assertFalse(result["ok"])
        self.assertTrue(any("non-standard PR branch" in error for error in result["errors"]))

    def test_check_pr_detached_with_head_branch(self) -> None:
        self.git("checkout", "-q", "-b", "feat/git-workflow")
        self.git("checkout", "-q", "--detach")
        result = git_workflow.check_pr(self.repo, head_branch="feat/git-workflow")
        self.assertTrue(result["ok"], result["errors"])
        self.assertTrue(any("detached" in warning for warning in result["warnings"]))

    def test_start_dry_run(self) -> None:
        result = git_workflow.start(self.repo, "feat/git-workflow", apply=False)
        self.assertTrue(result["ok"])
        self.assertFalse(result["applied"])
        self.assertTrue(result["path"].endswith("feat/git-workflow"))


if __name__ == "__main__":
    raise SystemExit(unittest.main())