#!/usr/bin/env python3
"""Tests for scripts/check_security_alerts.py using a fake gh executable."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("check_security_alerts.py")


class SecurityAlertScriptTests(unittest.TestCase):
    def run_script(self, alerts: str, checks: str | None = None, extra: list[str] | None = None) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            gh = bin_dir / "gh"
            gh.write_text(
                "#!/usr/bin/env bash\n"
                "case \"$*\" in\n"
                "  *code-scanning/alerts*) printf '%s' \"$FIXTURE_ALERTS\" ;;\n"
                "  *check-runs*) printf '%s' \"$FIXTURE_CHECKS\" ;;\n"
                "  *) echo 'unexpected gh call: $*' >&2; exit 1 ;;\n"
                "esac\n",
                encoding="utf-8",
            )
            gh.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
            env["FIXTURE_ALERTS"] = alerts
            env["FIXTURE_CHECKS"] = checks or '{"check_runs": [{"name": "Analyze (python)", "conclusion": "success"}]}'
            cmd = ["python3", str(SCRIPT), "check", "--repo", "owner/repo", "--sha", "abc123"]
            if extra:
                cmd.extend(extra)
            return subprocess.run(cmd, text=True, capture_output=True, env=env)

    def test_check_passes_with_zero_alerts(self) -> None:
        result = self.run_script("[]", extra=["--branch", "main"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OK (0 open code scanning alerts)", result.stdout)

    def test_check_fails_with_open_alert(self) -> None:
        alerts = '[{"number": 1, "rule": {"id": "actions/missing-workflow-permissions"}, "tool": {"name": "CodeQL"}, "affected_branch_name": "main", "url": "https://example.invalid/1"}]'
        result = self.run_script(alerts, extra=["--branch", "main"])
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("FAIL (1 open code scanning alerts)", result.stdout)
        self.assertIn("actions/missing-workflow-permissions", result.stdout)

    def test_audit_reports_but_does_not_fail(self) -> None:
        alerts = '[{"number": 1, "rule": {"id": "x"}, "tool": {"name": "CodeQL"}, "affected_branch_name": "main", "url": "https://example.invalid/1"}]'
        cmd = ["python3", str(SCRIPT), "audit", "--repo", "owner/repo"]
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            gh = bin_dir / "gh"
            gh.write_text(
                "#!/usr/bin/env bash\n"
                "case \"$*\" in\n"
                "  *code-scanning/alerts*) printf '%s' \"$FIXTURE_ALERTS\" ;;\n"
                "  *) echo 'unexpected gh call: $*' >&2; exit 1 ;;\n"
                "esac\n",
                encoding="utf-8",
            )
            gh.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
            env["FIXTURE_ALERTS"] = alerts
            result = subprocess.run(cmd, text=True, capture_output=True, env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("security-audit: FAIL (1 open", result.stdout)


if __name__ == "__main__":
    unittest.main()