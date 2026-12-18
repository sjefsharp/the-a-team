---
owners: [factory-owner]
review: 2027-01-17
---

# Code comments pilot

`CODE-COMMENT-001`: default-deny low-value comments in Python. Allow only a narrow load-bearing set. All changed/new Python files are strict; `--warn` is an explicit diagnostic, not the default.

## Policy

- Default: no explanatory comments.
- Prefer better names, extraction, type hints, and public API docstrings.
- Allow tool directives, actionable task markers with an owner/ticket/link, complete leading license headers, security notes, and non-obvious workarounds with a reference.
- Ban comments that restate code, commented-out code, decorative banners, and filler.
- Private filler docstrings are also out of scope; public API docstrings remain useful documentation.
- Strict: changed/new Python files; `--warn` only for explicit diagnostics.
- `.githooks/pre-commit`: staged strict check.
- `make lint-files`: strict changed-file report.
- `make check-comment-policy`: strict changed-file gate.
- `scripts/comment_policy.py`: Python tokenizer-based policy; text and JSON output; `--warn`.
- `scripts/lint_changed.py`: changed-file runner; Python only in the pilot; skips generated/vendored paths; optional ruff when installed.
- `hooks/comment_policy_hook.py`: post-edit findings for the agent; fail open.
- `skills/code-comments/SKILL.md`: agent workflow and examples.
- `.github/workflows/code-comments-check.yml`: required `code-comments` job for PRs and `main`.

The pilot is Python-only because the repo is Python/docs/Makefile-heavy. Add per-language parsers and policies only when a stack exists and you have tested the policy.

## Measurement

Track comment lines per 1,000 code lines, violations per PR, lint runtime, false positives, review rework, and token usage on representative tasks. Do not trade clarity for a lower comment count.