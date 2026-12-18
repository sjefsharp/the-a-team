#!/usr/bin/env python3
"""Inject an ambient ambition contract on each user turn.

Fail open: a hook error must not block the model call. In shadow mode, the hook
records the payload and emits no context. The skill remains the authority.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

CONTRACT = """AMBIENT AMBITION
Before answering a work goal: name the 10x outcome and baseline/metric; the structural move; the smallest reversible experiment; the outside check; rollback/non-goals.
If the ambitious option is unsafe or unfalsifiable, say so and choose the best bounded option."""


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
    return "msg:" + hashlib.sha256(_message(payload).encode("utf-8")).hexdigest()[:24]


def _state_path() -> str:
    return os.environ.get(
        "AMBITIOUS_HOOK_STATE", os.path.expanduser("~/.hermes/state/ambition-hook.json")
    )


def _shadow_path() -> str:
    return os.environ.get(
        "AMBITIOUS_HOOK_SHADOW_LOG",
        os.path.expanduser("~/.hermes/state/ambition-hook-shadow.jsonl"),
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


def _shadow_log(payload: dict[str, Any]) -> None:
    try:
        path = Path(_shadow_path())
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(
                json.dumps(
                    {
                        "turn_id": _turn_key(payload),
                        "has_message": bool(_message(payload)),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
    except OSError:
        pass


def _gate(payload: dict[str, Any]) -> None:
    if not _message(payload):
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


def _is_shadow() -> bool:
    return os.environ.get("AMBITIOUS_HOOK_SHADOW") == "1" or "--shadow" in sys.argv


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return
    if not isinstance(data, dict):
        return
    try:
        payload = _payload(data)
        if _is_shadow():
            _shadow_log(payload)
        else:
            _gate(payload)
    except Exception:
        return


if __name__ == "__main__":
    main()