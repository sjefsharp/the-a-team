#!/usr/bin/env python3
"""Inject a compact research gate on explicit current-facts questions.

Fail open: a hook error must not block the model call. The hook only injects an
instruction; it does not fetch or verify sources.
"""

from __future__ import annotations

import json
import os
import re
import sys
from typing import Any

CONTRACT = """RESEARCH GATE
Before answering: decide whether current external evidence is load-bearing.
If yes, use official docs/source first, cite what changes the answer, and give a current-as-of date.
If no, answer from repo/domain knowledge and label uncertainty; do not add citations for appearance.
Research: needed | not needed
Why: <one sentence>
Sources: <n> or none
Confidence: high | medium | low
Context7 is for library/framework/API docs, not general news, pricing, or security policy. If unavailable, say what you did not check."""

TRIGGER = re.compile(
    r"\b(current|latest|up to date|recent|new version|version|api|default|limit|pricing|"
    r"security|vulnerab|compatib|upgrade|migration)\b",
    re.IGNORECASE,
)


def _payload(data: dict[str, Any]) -> dict[str, Any]:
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
    return payload


def _message(payload: dict[str, Any]) -> str:
    return str(payload.get("user_message") or "")


def _turn_key(payload: dict[str, Any]) -> str:
    turn_id = payload.get("turn_id")
    if turn_id:
        return str(turn_id)
    import hashlib

    return "msg:" + hashlib.sha256(_message(payload).encode("utf-8")).hexdigest()[:24]


def _state_path() -> str:
    return os.environ.get(
        "RESEARCH_GATE_STATE", os.path.expanduser("~/.hermes/state/research-gate.json")
    )


def _read_turns() -> set[str]:
    try:
        with open(_state_path(), encoding="utf-8") as handle:
            data = json.loads(handle.read())
    except (OSError, json.JSONDecodeError):
        return set()
    turns = data.get("turns", [])
    return set(turns) if isinstance(turns, list) else set()


def _write_turns(turns: set[str]) -> None:
    path = _state_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump({"turns": sorted(turns)[-500:]}, handle, indent=2)
        handle.write("\n")
    os.replace(tmp, path)


def _gate(payload: dict[str, Any]) -> None:
    if payload.get("is_first_turn") is False:
        return
    if not _message(payload):
        return
    if not TRIGGER.search(_message(payload)):
        return
    turns = _read_turns()
    key = _turn_key(payload)
    if key in turns:
        return
    turns.add(key)
    try:
        _write_turns(turns)
    except OSError:
        pass
    sys.stdout.write(json.dumps({"context": CONTRACT}, ensure_ascii=False) + "\n")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return
    if not isinstance(data, dict):
        return
    try:
        _gate(_payload(data))
    except Exception:
        # Fail open; do not block the model call.
        return


if __name__ == "__main__":
    main()