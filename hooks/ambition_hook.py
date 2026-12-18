#!/usr/bin/env python3
"""Inject an ambition reminder, a post-research brief, or an automatic reframe.

Fail open: a hook error must not block the model call. In shadow mode, the hook
records the payload and emits no context. In reframe mode, every substantive
user turn gets an Ambitious Reframe. In brief mode, an explicit
research-complete marker adds an Ambitious Brief. The skill remains the authority.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from typing import Any

CONTRACT = """AMBIENT AMBITION
Before answering a work goal: name the 10x outcome and baseline/metric; the structural move; the smallest reversible experiment; the outside check; rollback/non-goals.
If the ambitious option is unsafe or unfalsifiable, say so and choose the best bounded option."""

BRIEF = """AMBITIOUS BRIEF
Research/framing complete. Before answering: name the 10x outcome and baseline/metric; choose the structural move; define the smallest reversible experiment; name the outside check; state rollback/non-goals. Preserve all original constraints. If the ambitious option is unsafe or unfalsifiable, say so and choose the best bounded option."""

REFRAME = """AMBITIOUS REFRAME
Before answering: reframe this request in domain-specific terms. Name the 10x outcome and baseline/metric; the structural move; the smallest reversible experiment; the outside check; rollback/non-goals. Preserve original constraints. If the ambitious option is unsafe or unfalsifiable, say so and choose the best bounded option."""

BRIEF_TRIGGERS = ("[[research-complete]]", "[[brief]]")


def _state_path() -> str:
    return os.environ.get(
        "AMBITIOUS_HOOK_STATE", os.path.expanduser("~/.hermes/state/ambition-hook.json")
    )


def _shadow_path() -> str:
    return os.environ.get(
        "AMBITIOUS_HOOK_SHADOW_LOG",
        os.path.expanduser("~/.hermes/state/ambition-hook-shadow.jsonl"),
    )


def _is_shadow() -> bool:
    return os.environ.get("AMBITIOUS_HOOK_SHADOW") == "1" or "--shadow" in sys.argv


def _is_brief(message: str) -> bool:
    return any(trigger in message for trigger in BRIEF_TRIGGERS)


def _shadow_log(payload: dict[str, Any], message: str, turn_id: str) -> None:
    try:
        path = _shadow_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(
                json.dumps(
                    {"turn_id": turn_id, "has_message": bool(message)},
                    ensure_ascii=False,
                )
                + "\n"
            )
    except OSError:
        pass


def _write_turn(turn_id: str, text: str) -> None:
    path = _state_path()
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.loads(handle.read())
    except (OSError, json.JSONDecodeError):
        data = {}
    raw_turns = data.get("turns", [])
    turns = [turn for turn in raw_turns if isinstance(turn, str)] if isinstance(raw_turns, list) else []
    if turn_id in turns:
        return
    turns.append(turn_id)
    turns = turns[-500:]
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump({"turns": turns}, handle, indent=2)
            handle.write("\n")
        os.replace(tmp, path)
    except OSError:
        return
    sys.stdout.write(json.dumps({"context": text}, ensure_ascii=False) + "\n")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return
    if not isinstance(data, dict):
        return
    try:
        extra = data.get("extra")
        payload: dict[str, Any] = extra if isinstance(extra, dict) else {}
        for key in (
            "turn_id",
            "user_message",
            "conversation_history",
            "is_first_turn",
            "args",
            "tool_args",
        ):
            if key in data:
                payload[key] = data[key]
        message = str(payload.get("user_message") or "")
        if not message:
            return
        turn_id = str(payload.get("turn_id") or "msg:" + hashlib.sha256(message.encode("utf-8")).hexdigest()[:24])
        if _is_shadow():
            _shadow_log(payload, message, turn_id)
            return
        if "--reframe" in sys.argv:
            _write_turn(turn_id, REFRAME)
            return
        if "--brief" in sys.argv:
            if _is_brief(message):
                _write_turn(turn_id, BRIEF)
            return
        _write_turn(turn_id, CONTRACT)
    except Exception:
        return


if __name__ == "__main__":
    main()