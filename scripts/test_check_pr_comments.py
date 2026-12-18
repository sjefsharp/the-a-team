#!/usr/bin/env python3
"""Tests for PR review-thread resolution checks."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from check_pr_comments import fetch_threads, summarize


class PrCommentTests(unittest.TestCase):
    def test_summarize_counts_unresolved_and_codex_threads(self) -> None:
        threads = [
            {
                "id": "1",
                "isResolved": True,
                "path": "ok.py",
                "line": 10,
                "comments": {"nodes": [{"author": {"login": "chatgpt-codex-connector"}}]},
            },
            {
                "id": "2",
                "isResolved": False,
                "path": "change.py",
                "line": 20,
                "comments": {"nodes": [{"author": {"login": "reviewer"}}]},
            },
            {
                "id": "3",
                "isResolved": False,
                "path": "codex.py",
                "line": 30,
                "comments": {"nodes": [{"author": {"login": "chatgpt-codex-connector"}}]},
            },
        ]

        summary = summarize("owner", "repo", 7, threads, "chatgpt-codex-connector")

        self.assertEqual(summary["threads"], 3)
        self.assertEqual(summary["unresolved"], 2)
        self.assertEqual(summary["codex_unresolved"], 1)
        self.assertEqual([item["path"] for item in summary["unresolved_threads"]], ["change.py", "codex.py"])

    def test_fetch_threads_follows_pagination(self) -> None:
        responses = [
            {
                "data": {
                    "repository": {
                        "pullRequest": {
                            "reviewThreads": {
                                "nodes": [{"id": "1", "isResolved": True}],
                                "pageInfo": {"hasNextPage": True, "endCursor": "next"},
                            }
                        }
                    }
                }
            },
            {
                "data": {
                    "repository": {
                        "pullRequest": {
                            "reviewThreads": {
                                "nodes": [{"id": "2", "isResolved": False}],
                                "pageInfo": {"hasNextPage": False, "endCursor": None},
                            }
                        }
                    }
                }
            },
        ]

        with patch("check_pr_comments.run_gh", side_effect=responses) as run_gh:
            threads = fetch_threads("owner", "repo", 7)

        self.assertEqual([thread["id"] for thread in threads], ["1", "2"])
        self.assertEqual(run_gh.call_count, 2)
        self.assertIsNone(run_gh.call_args_list[0].args[1]["after"])
        self.assertEqual(run_gh.call_args_list[1].args[1]["after"], "next")


if __name__ == "__main__":
    unittest.main()