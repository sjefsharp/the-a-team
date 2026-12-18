#!/usr/bin/env python3
"""Check GitHub PR review-thread resolution with GraphQL.

Exit 0 only when every review thread is resolved. Use --json for machine-readable output.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from typing import Any

QUERY = """
query($owner:String!, $repo:String!, $pr:Int!, $after:String) {
  repository(owner:$owner, name:$repo) {
    pullRequest(number:$pr) {
      reviewThreads(first:100, after:$after) {
        nodes {
          id
          isResolved
          path
          line
          comments(first:100) {
            nodes {
              author { login }
              body
              createdAt
            }
          }
        }
        pageInfo { hasNextPage endCursor }
      }
    }
  }
}
"""


def run_gh(query: str, variables: dict[str, Any]) -> dict[str, Any]:
    cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
    for key, value in variables.items():
        if value is None:
            continue
        cmd.extend(["-F", f"{key}={value}"])
    result = subprocess.run(cmd, text=True, capture_output=True)
    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "gh api graphql failed")
    return json.loads(result.stdout)


def fetch_threads(owner: str, repo: str, pr: int) -> list[dict[str, Any]]:
    threads: list[dict[str, Any]] = []
    after: str | None = None
    while True:
        data = run_gh(
            QUERY,
            {"owner": owner, "repo": repo, "pr": pr, "after": after},
        )
        connection = (
            data.get("data", {})
            .get("repository", {})
            .get("pullRequest", {})
            .get("reviewThreads", {})
        )
        threads.extend(connection.get("nodes", []))
        page_info = connection.get("pageInfo") or {}
        if not page_info.get("hasNextPage"):
            break
        after = page_info.get("endCursor")
    return threads


def summarize(owner: str, repo: str, pr: int, threads: list[dict[str, Any]], codex_author: str) -> dict[str, Any]:
    unresolved = [thread for thread in threads if not thread.get("isResolved")]

    def has_author(thread: dict[str, Any], login: str) -> bool:
        return any(
            (comment.get("author") or {}).get("login") == login
            for comment in (thread.get("comments") or {}).get("nodes", [])
        )

    codex_unresolved = [thread for thread in unresolved if has_author(thread, codex_author)]
    return {
        "pr": f"{owner}/{repo}#{pr}",
        "threads": len(threads),
        "unresolved": len(unresolved),
        "codex_author": codex_author,
        "codex_unresolved": len(codex_unresolved),
        "unresolved_threads": [
            {
                "id": thread.get("id"),
                "path": thread.get("path"),
                "line": thread.get("line"),
                "authors": [
                    (comment.get("author") or {}).get("login")
                    for comment in (thread.get("comments") or {}).get("nodes", [])
                ],
            }
            for thread in unresolved
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default="sjefsharp/the-a-team", help="OWNER/REPO")
    parser.add_argument("--pr", type=int, required=True, help="Pull request number")
    parser.add_argument("--codex-author", default="chatgpt-codex-connector")
    parser.add_argument("--json", action="store_true", help="Print a JSON summary")
    args = parser.parse_args()

    if "/" not in args.repo:
        raise SystemExit("--repo must be OWNER/REPO")
    owner, name = args.repo.split("/", 1)
    threads = fetch_threads(owner, name, args.pr)
    summary = summarize(owner, name, args.pr, threads, args.codex_author)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"{summary['pr']}: {summary['threads']} thread(s), {summary['unresolved']} unresolved")
        for thread in summary["unresolved_threads"]:
            location = f"{thread['path']}:{thread['line']}" if thread["path"] else "review thread"
            authors = ", ".join(author for author in thread["authors"] if author) or "unknown"
            print(f"- {location} — authors: {authors}")
        if summary["codex_unresolved"]:
            print(f"Codex unresolved threads: {summary['codex_unresolved']}")

    return 1 if summary["unresolved"] else 0


if __name__ == "__main__":
    raise SystemExit(main())