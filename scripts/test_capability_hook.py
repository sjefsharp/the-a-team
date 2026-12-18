#!/usr/bin/env python3
"""Tests for the capability mapping hook."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import capability_map  # noqa: E402
import capability_hook  # noqa: E402


HOOK = Path(__file__).resolve().parent / "capability_hook.py"


MINIMAL_REGISTRY = {
    "version": 1,
    "autonomy": "T0",
    "owner": "factory-owner",
    "last_scan": "2026-12-17",
    "next_review": "2026-12-24",
    "profiles": [{"name": "swe", "role": "implementation", "status": "present"}],
    "skills": [],
    "hooks": [],
    "capabilities": [
        {
            "id": "software-engineering",
            "name": "Software engineering",
            "status": "covered",
            "demand": ["implementation tasks"],
            "assets": [],
            "gap_type": "none",
            "minimal_fix": "none",
            "owner": "swe",
        }
    ],
    "gaps": [],
    "decisions": [],
}


class CapabilityHookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.state = self.root / "state"
        self.factory = self.repo / "docs" / "factory"
        self.factory.mkdir(parents=True)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        hermes = self.bin / "hermes"
        hermes.write_text(
            "#!/usr/bin/env python3\n"
            "import sys\n"
            "if sys.argv[1:3] == ['profile', 'list']:\n"
            "    print('swe')\n",
            encoding="utf-8",
        )
        hermes.chmod(0o755)
        (self.repo / "scripts").mkdir()
        (self.repo / "scripts" / "capability_map.py").write_text(
            (SCRIPTS / "capability_map.py").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (self.factory / "capability-map.yaml").write_text(
            yaml.safe_dump(MINIMAL_REGISTRY, sort_keys=False),
            encoding="utf-8",
        )
        (self.factory / "capability-map.md").write_text(
            capability_map.generate_markdown(MINIMAL_REGISTRY),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_hook(self, mode: str, payload: dict) -> dict:
        env = os.environ.copy()
        env["CAPABILITY_STATE_DIR"] = str(self.state)
        env["CAPABILITY_SCAN_TTL_SECONDS"] = "0"
        env["PATH"] = f"{self.bin}{os.pathsep}{env.get('PATH', '')}"
        result = subprocess.run(
            [sys.executable, str(HOOK), mode, "--repo", str(self.repo)],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout or "{}")

    def test_prompt_on_delegation_keyword(self) -> None:
        result = self.run_hook("prompt", {"extra": {"user_message": "delegate this to a new web bot"}})
        self.assertIn("Capability check", result.get("context", ""))

    def test_prompt_deduplicates_same_text(self) -> None:
        payload = {"extra": {"user_message": "delegate this to a new web bot"}}
        first = self.run_hook("prompt", payload)
        second = self.run_hook("prompt", payload)
        self.assertIn("Capability check", first.get("context", ""))
        self.assertEqual(second, {})

    def test_remind_scans_with_yaml_capable_interpreter(self) -> None:
        result = self.run_hook("remind", {})
        self.assertEqual(result, {})

    def test_gap_writes_candidate(self) -> None:
        self.run_hook("gap", {"extra": {"tool_name": "gh", "error": "permission denied"}})
        data = json.loads((self.state / "capability-latest.json").read_text(encoding="utf-8"))
        self.assertEqual(data["tool"], "gh")
        self.assertIn("permission denied", data["error"])

    def test_observe_logs_metadata_only(self) -> None:
        self.run_hook("observe", {"extra": {"user_message": "done"}})
        events = [json.loads(line) for line in (self.state / "capability-events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[-1]["event"], "post_llm")
        self.assertFalse(events[-1].get("response_text"))

    def test_scan_missing_repo(self) -> None:
        results, error = capability_hook._scan(str(self.root / "missing"))
        self.assertEqual(results, [])
        self.assertIn("repository not found", error or "")


if __name__ == "__main__":
    unittest.main()