#!/usr/bin/env python3
"""Probe Context7's MCP endpoint without installing it in Hermes."""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.error
import urllib.request
from typing import Any

URL = os.environ.get("CONTEXT7_MCP_URL", "https://mcp.context7.com/mcp")


def _parse_body(body: str) -> dict[str, Any]:
    for line in body.splitlines():
        if line.startswith("data:"):
            payload = line[5:].strip()
            if payload:
                return json.loads(payload)
    return json.loads(body)


def _call(payload: dict[str, Any], session: str | None) -> tuple[dict[str, Any], str | None]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session:
        headers["Mcp-Session-Id"] = session
    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8", errors="replace")
            next_session = response.headers.get("Mcp-Session-Id") or session
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    return _parse_body(body), next_session


def _result(message: dict[str, Any]) -> dict[str, Any]:
    if "error" in message:
        raise RuntimeError(json.dumps(message["error"], ensure_ascii=False))
    return message.get("result", {})


def probe(library: str, question: str) -> dict[str, Any]:
    init, _ = _call(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "research-gate-trial", "version": "0.1"},
            },
        },
        None,
    )
    _result(init)
    tools, _ = _call({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, None)
    resolved, _ = _call(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "resolve-library-id",
                "arguments": {"libraryName": library, "query": question},
            },
        },
        None,
    )
    resolved_text = _result(resolved).get("content", [{}])[0].get("text", "")
    library_id = _result(resolved).get("libraryId") or _result(resolved).get("id")
    if not library_id:
        match = re.search(r"Context7-compatible library ID:\s*(/[^\s\n]+)", resolved_text)
        if match:
            library_id = match.group(1)
    if not library_id:
        raise RuntimeError(f"no library id: {resolved_text[:1000]}")
    docs, _ = _call(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "query-docs",
                "arguments": {"libraryId": library_id, "query": question},
            },
        },
        None,
    )
    return {
        "library": library,
        "question": question,
        "libraryId": library_id,
        "tools": [item.get("name") for item in _result(tools).get("tools", [])],
        "docs": _result(docs),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", default="PyYAML")
    parser.add_argument("--question", default="How does safe_load work?")
    args = parser.parse_args()
    result = probe(args.library, args.question)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())