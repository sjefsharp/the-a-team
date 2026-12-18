#!/usr/bin/env python3
"""Shared AGENTS.md rule parsing helpers."""

from __future__ import annotations

import re


def rule_id(line: str) -> str | None:
    if not line.startswith("### "):
        return None
    candidate = line[4:].split(" — ", 1)[0].strip()
    prefix, separator, suffix = candidate.rpartition("-")
    if not separator or len(suffix) != 3 or not suffix.isdigit():
        return None
    if not re.fullmatch(r"[A-Z][A-Z0-9-]*", prefix):
        return None
    return candidate


def rule_ids(text: str) -> list[str]:
    ids: list[str] = []
    for line in text.splitlines():
        current = rule_id(line)
        if current is not None:
            ids.append(current)
    return ids


def blocks(text: str) -> dict[str, str]:
    result: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for line in text.splitlines(keepends=True):
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            if line.startswith("### "):
                if current is not None:
                    result[current] = "".join(buffer)
                current = rule_id(line)
                buffer = [line] if current is not None else []
            elif current is not None and level <= 3:
                result[current] = "".join(buffer)
                current = None
                buffer = []
        elif current is not None:
            buffer.append(line)
    if current is not None:
        result[current] = "".join(buffer)
    return result


def label_count(block: str, label: str) -> int:
    return len(re.findall(rf"^\s*-\s*\*\*{re.escape(label)}:\*\*", block, re.M))