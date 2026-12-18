#!/usr/bin/env python3
"""Tests for scripts/check_security_alerts.py using mocked GitHub API reads."""

from __future__ import annotations

import importlib.util
import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).with_name("check_security_alerts.py")
SPEC = importlib.util.spec_from_file_location("check_security_alerts", SCRIPT)
assert SPEC is not None
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class SecurityAlertScriptTests(unittest.TestCase):
    def run_main(
        self,
        command: str,
        alerts: str,
        checks: str | None = None,
        extra: list[str] | None = None,
    ) -> tuple[int, str]:
        checks_payload = checks or '{"check_runs": [{"name": "Analyze (python)", "conclusion": "success"}]}'

        def fake_api(path: str):
            if "code-scanning/alerts" in path:
                return json.loads(alerts)
            if "check-runs" in path:
                return json.loads(checks_payload)["check_runs"]
            raise AssertionError(f"unexpected API path: {path}")

        buffer = io.StringIO()
        argv = [command, "--repo", "owner/repo"]
        if command == "check":
            argv.extend(["--sha", "abc123"])
        argv.extend(extra or [])
        with mock.patch.object(MODULE, "_api_items", side_effect=fake_api), redirect_stdout(buffer):
            code = MODULE.main(argv)
        return code, buffer.getvalue()

    def test_check_passes_with_zero_alerts(self) -> None:
        code, output = self.run_main("check", "[]", extra=["--branch", "main"])
        self.assertEqual(code, 0, output)
        self.assertIn("OK (0 open code scanning alerts)", output)

    def test_check_fails_with_open_alert(self) -> None:
        alerts = '[{"number": 1, "rule": {"id": "actions/missing-workflow-permissions"}, "tool": {"name": "CodeQL"}, "affected_branch_name": "main", "url": "https://example.invalid/1"}]'
        code, output = self.run_main("check", alerts, extra=["--branch", "main"])
        self.assertEqual(code, 1, output)
        self.assertIn("FAIL (1 open code scanning alerts)", output)
        self.assertIn("actions/missing-workflow-permissions", output)

    def test_audit_reports_but_does_not_fail(self) -> None:
        alerts = '[{"number": 1, "rule": {"id": "x"}, "tool": {"name": "CodeQL"}, "affected_branch_name": "main", "url": "https://example.invalid/1"}]'
        code, output = self.run_main("audit", alerts)
        self.assertEqual(code, 0, output)
        self.assertIn("security-audit: FAIL (1 open", output)


if __name__ == "__main__":
    unittest.main()