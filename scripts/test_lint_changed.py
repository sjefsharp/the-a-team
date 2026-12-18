#!/usr/bin/env python3
"""Tests for the changed-file runner."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "lint_changed.py"


class LintChangedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "sample.py"

    def write(self, text: str) -> None:
        self.path.write_text(text, encoding="utf-8")

    def run_lint(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--paths", str(self.path), *extra],
            text=True,
            capture_output=True,
            check=False,
            cwd=ROOT,
        )

    def run_lint_cwd(
        self,
        cwd: Path,
        *extra: str,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *extra],
            text=True,
            capture_output=True,
            check=False,
            cwd=cwd,
            env=env,
        )

    def init_repo(self) -> Path:
        repo = Path(self.temp.name) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
        subprocess.run(
            ["git", "config", "user.email", "test@example.com"],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["git", "config", "user.name", "Test"],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        (repo / "clean.py").write_text("x = 1\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        subprocess.run(
            ["git", "commit", "-m", "initial"],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        return repo

    def test_strict_fails_on_low_value_comment(self) -> None:
        self.write("x = 1  # obvious\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)

    def test_default_is_strict_for_modified_file(self) -> None:
        repo = self.init_repo()
        clean = repo / "clean.py"
        clean.write_text("x = 1  # obvious\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        subprocess.run(
            ["git", "commit", "-m", "add comment"],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        result = self.run_lint_cwd(repo, "--base", "HEAD~1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)

    def test_warn_passes(self) -> None:
        self.write("x = 1  # obvious\n")
        result = self.run_lint("--warn")
        self.assertEqual(result.returncode, 0)
        self.assertIn("low-value comment", result.stdout)

    def test_non_python_is_not_checked(self) -> None:
        self.path = Path(self.temp.name) / "README.md"
        self.write("# Title\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 0)

    def test_vendored_python_is_skipped(self) -> None:
        self.path = Path(self.temp.name) / "vendor" / "sample.py"
        self.path.parent.mkdir()
        self.write("x = 1  # obvious\n")
        result = self.run_lint()
        self.assertEqual(result.returncode, 0)

    def test_staged_index_content_is_used(self) -> None:
        repo = self.init_repo()
        bad = repo / "bad.py"
        bad.write_text("x = 1  # obvious\n", encoding="utf-8")
        subprocess.run(["git", "add", "bad.py"], cwd=repo, check=True)
        bad.write_text("x = 1\n", encoding="utf-8")
        result = self.run_lint_cwd(repo, "--staged")
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)

    def test_staged_clean_index_ignores_dirty_worktree(self) -> None:
        repo = self.init_repo()
        clean = repo / "clean.py"
        clean.write_text("y = 2\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        clean.write_text("x = 1  # obvious\n", encoding="utf-8")
        result = self.run_lint_cwd(repo, "--staged")
        self.assertEqual(result.returncode, 0)

    def test_staged_unicode_filename_is_checked(self) -> None:
        repo = self.init_repo()
        name = "caf\u00e9.py"
        (repo / name).write_text("x = 1  # obvious\n", encoding="utf-8")
        subprocess.run(["git", "add", name], cwd=repo, check=True)
        result = self.run_lint_cwd(repo, "--staged")
        self.assertEqual(result.returncode, 1)
        self.assertIn("low-value comment", result.stdout)

    def test_warn_ignores_ruff_failure(self) -> None:
        repo = self.init_repo()
        (repo / "clean.py").write_text("y = 2\n", encoding="utf-8")
        subprocess.run(["git", "add", "clean.py"], cwd=repo, check=True)
        bin_dir = Path(self.temp.name) / "bin"
        bin_dir.mkdir()
        ruff = bin_dir / "ruff"
        ruff.write_text("#!/bin/sh\necho 'fake ruff failure' >&2\nexit 1\n", encoding="utf-8")
        ruff.chmod(0o755)
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = f"{bin_dir}:{old_path}"
        try:
            result = self.run_lint_cwd(repo, "--staged", "--warn")
        finally:
            os.environ["PATH"] = old_path
        self.assertEqual(result.returncode, 0)
        self.assertIn("fake ruff failure", result.stderr)


if __name__ == "__main__":
    unittest.main()