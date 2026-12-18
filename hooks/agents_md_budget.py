#!/usr/bin/env python3
"""Hermes hooks: block context creation at the root cap and remind near it."""

from __future__ import annotations

import json
import sys
from pathlib import Path

CAP = 100
REMIND_AT = 99


def root_lines() -> int | None:
    root = Path.cwd() / "AGENTS.md"
    if not root.exists():
        return None
    return len(root.read_text(encoding="utf-8").splitlines())


def tool_block(payload: dict[str, object]) -> dict[str, str] | None:
    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    command = tool_input.get("command")
    if not isinstance(command, str) or "make new-context" not in command:
        return None
    lines = root_lines()
    if lines is None or lines < CAP:
        return None
    return {
        "action": "block",
        "message": (
            f"Root AGENTS.md is at {lines}/{CAP} lines. "
            "Use skills/agents-md-budget to propose a move or condense, "
            "then rerun make new-context."
        ),
    }


def llm_context(payload: dict[str, object]) -> dict[str, str] | None:
    extra = payload.get("extra")
    if not isinstance(extra, dict) or not extra.get("is_first_turn"):
        return None
    lines = root_lines()
    if lines is None or lines < REMIND_AT:
        return None
    return {
        "context": (
            f"Root AGENTS.md is at {lines}/{CAP} lines. "
            "Use skills/agents-md-budget before adding a context row."
        )
    }


def main() -> int:
    payload = json.load(sys.stdin)
    event = payload.get("hook_event_name") or ""
    output: dict[str, str] | None = None
    if event == "pre_tool_call":
        output = tool_block(payload)
    elif event == "pre_llm_call":
        output = llm_context(payload)
    if output is not None:
        print(json.dumps(output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())