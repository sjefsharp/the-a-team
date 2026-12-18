#!/usr/bin/env python3
"""Tests for the AGENTS budget guard hook."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "agents_md_budget.py"


class HookTests(unittest.TestCase):
    def run_hook(self, event: str, command: str | None = None, lines: int = 100) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "AGENTS.md"
            root.write_text("\n".join(f"line {index}" for index in range(1, lines + 1)) + "\n")
            payload: dict[str, object] = {
                "hook_event_name": event,
                "cwd": tmp,
                "extra": {"is_first_turn": True},
            }
            if command is not None:
                payload["tool_input"] = {"command": command}
            result = subprocess.run(
                [sys.executable, str(HOOK)],
                input=json.dumps(payload),
                text=True,
                capture_output=True,
                check=True,
                cwd=tmp,
            )
            return result.stdout

    def test_blocks_context_creation_at_cap(self) -> None:
        output = self.run_hook("pre_tool_call", "make new-context NAME=x SCOPE=y OWNS=z PUBLISHES=w CONSUMES=v")
        self.assertIn('"action"', output)
        self.assertIn("block", output)
        self.assertIn("skills/agents-md-budget", output)

    def test_allows_headroom_for_context_creation(self) -> None:
        output = self.run_hook("pre_tool_call", "make new-context NAME=x SCOPE=y OWNS=z PUBLISHES=w CONSUMES=v", lines=99)
        self.assertEqual(output, "")

    def test_reminds_near_cap_before_llm_call(self) -> None:
        output = self.run_hook("pre_llm_call")
        self.assertIn("skills/agents-md-budget", output)


if __name__ == "__main__":
    unittest.main()