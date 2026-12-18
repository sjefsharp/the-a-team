#!/usr/bin/env python3
"""Tests for the read-only documentation drift detector."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DETECTOR = REPO / "scripts/doc_drift.py"
MANIFEST = REPO / "docs/factory/docs-manifest.json"


class DocDriftTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("checkout", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "Test User")
        (self.repo / "docs/factory").mkdir(parents=True)
        (self.repo / "factory").mkdir()
        shutil.copy(MANIFEST, self.repo / "docs/factory/docs-manifest.json")
        (self.repo / "README.md").write_text("# seed\n", encoding="utf-8")
        (self.repo / "factory/AGENTS.md").write_text("# factory\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "seed")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True,
            text=True,
            capture_output=True,
        ).stdout

    def detector(self, scope: str, *extra: str) -> tuple[int, dict]:
        proc = subprocess.run(
            [
                sys.executable,
                str(DETECTOR),
                "--repo",
                str(self.repo),
                "--manifest",
                "docs/factory/docs-manifest.json",
                "--scope",
                scope,
                "--format",
                "json",
                *extra,
            ],
            text=True,
            capture_output=True,
        )
        data = json.loads(proc.stdout) if proc.stdout.strip() else {}
        return proc.returncode, data

    def test_worktree_agents_change_is_high_confidence(self) -> None:
        (self.repo / "factory/AGENTS.md").write_text("# factory\n# change\n", encoding="utf-8")
        code, report = self.detector("worktree")
        self.assertEqual(code, 0)
        self.assertEqual(report["changed_count"], 1)
        candidates = {item["path"]: item for item in report["candidates"]}
        self.assertIn("factory/AGENTS.md", candidates)
        self.assertEqual(candidates["factory/AGENTS.md"]["confidence"], "high")

    def test_staged_scope(self) -> None:
        (self.repo / "factory/AGENTS.md").write_text("# factory\n# staged\n", encoding="utf-8")
        self.git("add", "factory/AGENTS.md")
        code, report = self.detector("staged")
        self.assertEqual(code, 0)
        self.assertEqual(report["changed_count"], 1)
        self.assertTrue(any(c["path"] == "factory/AGENTS.md" for c in report["candidates"]))

    def test_branch_scope_against_main(self) -> None:
        self.git("checkout", "-q", "-b", "feature")
        (self.repo / "factory/AGENTS.md").write_text("# factory\n# branch\n", encoding="utf-8")
        self.git("add", "factory/AGENTS.md")
        self.git("commit", "-qm", "branch change")
        code, report = self.detector("branch", "--base", "main")
        self.assertEqual(code, 0)
        self.assertEqual(report["changed_count"], 1)
        self.assertTrue(any(c["path"] == "factory/AGENTS.md" for c in report["candidates"]))

    def test_no_changes_has_no_candidates(self) -> None:
        code, report = self.detector("worktree")
        self.assertEqual(code, 0)
        self.assertEqual(report["changed_count"], 0)
        self.assertEqual(report["candidate_count"], 0)

    def test_fail_on_high_exit_code(self) -> None:
        (self.repo / "factory/AGENTS.md").write_text("# factory\n# change\n", encoding="utf-8")
        code, _ = self.detector("worktree", "--fail-on", "high")
        self.assertEqual(code, 1)

    def test_report_outside_repo_rejected(self) -> None:
        outside = self.repo.parent / "report.md"
        proc = subprocess.run(
            [
                sys.executable,
                str(DETECTOR),
                "--repo",
                str(self.repo),
                "--manifest",
                "docs/factory/docs-manifest.json",
                "--report",
                str(outside),
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("--report must be inside", proc.stderr)
        self.assertFalse(outside.exists())

    def test_base_option_injection_rejected(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(DETECTOR),
                "--repo",
                str(self.repo),
                "--manifest",
                "docs/factory/docs-manifest.json",
                "--base=--upload-pack=touch /tmp/pwned",
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("git ref must not start with", proc.stderr)
        self.assertFalse(Path("/tmp/pwned").exists())


if __name__ == "__main__":
    unittest.main()