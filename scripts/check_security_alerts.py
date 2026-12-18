#!/usr/bin/env python3
"""Check GitHub code scanning alerts.

`audit` reports open alerts and exits 0. `check` is the CI gate: it fails when
any open alert is visible for the requested ref/branch. When a SHA is supplied,
wait for CodeQL/Analyze check runs to finish before reading alerts so an
incomplete analysis cannot be mistaken for a clean result.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import quote

DEFAULT_REPO = "sjefsharp/the-a-team"


def _token() -> str:
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        value = os.environ.get(key)
        if value:
            return value
    proc = subprocess.run(["gh", "auth", "token"], text=True, capture_output=True, check=True)
    return proc.stdout.strip()


def _api_items(path: str) -> list[dict[str, Any]]:
    page = 1
    items: list[dict[str, Any]] = []
    while True:
        separator = "&" if "?" in path else "?"
        url = f"https://api.github.com/{path}{separator}page={page}&per_page=100"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {_token()}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.loads(response.read().decode("utf-8"))
                link = response.headers.get("Link", "")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"GitHub API {url} failed: {exc.code} {detail}") from exc
        if isinstance(payload, list):
            items.extend(payload)
        elif isinstance(payload, dict) and "check_runs" in payload:
            items.extend(payload["check_runs"])
        else:
            items.append(payload)
        if 'rel="next"' not in link:
            break
        page += 1
    return [item for item in items if isinstance(item, dict)]


def fetch_alerts(
    repo: str,
    *,
    state: str = "open",
    ref: str | None = None,
    branch: str | None = None,
) -> list[dict[str, Any]]:
    target = ref or branch
    path = f"repos/{repo}/code-scanning/alerts?state={state}&per_page=100"
    if target:
        path += f"&ref={quote(target, safe='')}"
    return _api_items(path)


def fetch_check_runs(repo: str, sha: str) -> list[dict[str, Any]]:
    path = f"repos/{repo}/commits/{sha}/check-runs?filter=latest&per_page=100"
    return _api_items(path)


def resolve_sha(repo: str, target: str) -> str:
    items = _api_items(f"repos/{repo}/commits/{quote(target, safe='')}")
    if not items:
        raise RuntimeError(f"could not resolve {target} to a commit")
    sha = items[0].get("sha")
    if not sha:
        raise RuntimeError(f"could not resolve {target} to a commit SHA")
    return str(sha)


def wait_for_codeql(repo: str, sha: str, *, timeout: int = 300, interval: int = 5) -> list[dict[str, Any]]:
    deadline = time.monotonic() + timeout
    while True:
        runs = [
            run
            for run in fetch_check_runs(repo, sha)
            if "analyze" in str(run.get("name", "")).lower()
        ]
        complete = {"success", "failure", "neutral", "cancelled", "skipped"}
        if runs and all(run.get("conclusion") in complete for run in runs):
            return runs
        if time.monotonic() >= deadline:
            names = ", ".join(str(run.get("name")) for run in runs) or "none"
            raise RuntimeError(f"CodeQL/Analyze checks did not finish within {timeout}s (found: {names})")
        time.sleep(interval)


def format_alerts(alerts: list[dict[str, Any]], *, mode: str = "check") -> str:
    prefix = "security-audit" if mode == "audit" else "security-gate"
    if not alerts:
        return f"{prefix}: OK (0 open code scanning alerts)"
    lines = [f"{prefix}: FAIL ({len(alerts)} open code scanning alerts)"]
    for alert in alerts:
        rule = str(alert.get("rule", {}).get("id", "unknown-rule"))
        tool = str(alert.get("tool", {}).get("name", "unknown-tool"))
        branch = str(alert.get("affected_branch_name") or "unknown-branch")
        lines.append(f"- #{alert.get('number')} [{rule}] ({tool}, {branch}): {alert.get('url')}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="report open code scanning alerts")
    audit.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPO))
    audit.add_argument("--ref", default=None)
    audit.add_argument("--branch", default=None)

    check = sub.add_parser("check", help="fail on open code scanning alerts")
    check.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPO))
    check.add_argument("--sha", default=None, help="commit SHA used for CodeQL check-run readiness")
    check.add_argument("--ref", default=None, help="PR ref, e.g. refs/pull/18/head")
    check.add_argument("--branch", default=None, help="branch name, e.g. main")
    check.add_argument("--timeout", type=int, default=300, help="CodeQL wait timeout in seconds")
    check.add_argument("--no-wait", action="store_true", help="do not wait for Analyze check runs")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    ref = getattr(args, "ref", None)
    branch = getattr(args, "branch", None)
    if ref and branch:
        print("error: use --ref or --branch, not both", file=sys.stderr)
        return 2

    if args.command == "audit":
        alerts = fetch_alerts(args.repo, ref=ref)
        print(format_alerts(alerts, mode="audit"))
        return 0

    if args.command == "check":
        if not ref and not branch:
            branch = "main"
        sha = args.sha
        if not sha and not args.no_wait:
            sha = resolve_sha(args.repo, ref or branch or "main")
        if sha and not args.no_wait:
            wait_for_codeql(args.repo, sha, timeout=args.timeout)
        alerts = fetch_alerts(args.repo, ref=ref, branch=branch)
        print(format_alerts(alerts))
        return 1 if alerts else 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())