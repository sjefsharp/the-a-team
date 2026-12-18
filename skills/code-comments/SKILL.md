---
name: code-comments
description: Use when editing Python code or changing the code-comment policy. Prefer names, extraction, and type hints; allow only narrow, load-bearing comments.
---

# Code comments

Use this skill when writing or changing Python code, or when a task touches the comment policy. The pilot is default-deny for low-value comments.

## Default

Do not add explanatory comments. If the code needs a comment to be clear, improve the code first:

- Rename the variable, function, class, or module.
- Extract a helper with a name that states the intent.
- Add a type hint or a small docstring for a public API.
- Split a long function into named steps.

## Allowlist

Allowed comments:

- Shebang, encoding/credits, and complete leading license headers.
- Tool directives: `# noqa`, `# type: ignore`, `# pyright: ignore`, `# pragma: no cover`, `# fmt: off/on`, `# isort: off/skip`, `# ruff: noqa`, `# flake8: noqa`, coverage/spellchecker ignores, and `# nosec`.
- Actionable TODO/FIXME/HACK/XXX with an owner, ticket number, or link. `# TODO: fix this` is not enough.
- Security/vulnerability notes.
- Non-obvious workarounds with a ticket or link.

Everything else is a violation, including comments that restate the code, commented-out code, decorative banners, and filler such as “set x to y.”

## Workflow

1. Read the surrounding code and name the intent.
2. Prefer a rename, extraction, type hint, or docstring over a comment.
3. If a comment is still required, make it factual and load-bearing.
4. Run `make lint-files` for a strict changed-file report, or `python3 scripts/comment_policy.py <path>` for one file.
5. Run `make check-comment-policy` or `python3 scripts/lint_changed.py --base origin/main` for the strict gate.
6. Do not add comments to satisfy a linter; remove the comment or fix the code.

## Pilot status

The pilot is strict for changed/new Python; `--warn` is only an explicit diagnostic. The hook reports findings after a file edit; CI/pre-commit remain the authoritative gate.