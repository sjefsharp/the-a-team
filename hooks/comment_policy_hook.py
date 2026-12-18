#!/usr/bin/env python3
"""Inject Python comment-policy findings after a file edit.

Fail open: a hook error must not block the tool call. The policy script remains
the source of truth; this hook only reports findings to the model.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


def _payload(data: dict[str, Any]) -> dict[str, Any]:
    extra = data.get("extra")
    payload: dict[str, Any] = extra if isinstance(extra, dict) else {}
    for key in ("tool_args", "args", "path", "filePath", "filepath"):
        if key in data:
            payload[key] = data[key]
    return payload


def _path(payload: dict[str, Any]) -> Path | None:
    source = payload.get("tool_args")
    if not isinstance(source, dict):
        source = payload.get("args")
    if not isinstance(source, dict):
        source = {}
    value = (
        source.get("path")
        or source.get("filePath")
        or source.get("filepath")
        or payload.get("path")
        or payload.get("filePath")
        or payload.get("filepath")
    )
    if not value:
        return None
    path = Path(str(value))
    return path if path.is_absolute() else Path.cwd() / path


def _findings(repo: Path, path: Path) -> list[dict[str, Any]]:
    if path.suffix != ".py" or not path.is_file():
        return []
    script = repo / "scripts" / "comment_policy.py"
    if not script.is_file():
        return []
    result = subprocess.run(
        [sys.executable, str(script), str(path), "--format", "json"],
        check=False,
        capture_output=True,
        text=True,
        timeout=20,
    )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    violations = payload.get("violations")
    return violations if isinstance(violations, list) else []


def main() -> None:
    parser = argparse.ArgumentParser(description="Comment-policy post-tool hook")
    parser.add_argument("--repo", default=".")
    args = parser.parse_args()
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, OSError):
        return
    if not isinstance(data, dict):
        return
    repo = Path(args.repo).resolve()
    path = _path(_payload(data))
    if path is None:
        return
    findings = _findings(repo, path)
    if not findings:
        return
    lines = [
        f"{item.get('path')}:{item.get('line')}: {item.get('reason')}: {item.get('text')}"
        for item in findings
    ]
    sys.stdout.write(
        json.dumps(
            {
                "context": (
                    "COMMENT POLICY FINDINGS\n"
                    + "\n".join(lines)
                    + "\nRemove low-value comments; prefer names, extraction, and type hints. "
                    "Allowed comments are tool directives, actionable TODOs with an owner/ticket/link, "
                    "license text, and security notes. Do not add comments just to explain obvious code."
                )
            },
            ensure_ascii=False,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()