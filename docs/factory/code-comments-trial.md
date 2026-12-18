# Code-comments pilot

Date: 2026-12-18  
Scope: Python-only `CODE-COMMENT-001`. All changed/new Python files are strict; `--warn` is an explicit diagnostic.
Status: this PR removes the 14 legacy comments, switches the default to strict, and adds the required `code-comments` CI check.

## Baseline

The first pilot run reported 14 low-value comments in 5 files. This PR removes all of them; the repo-wide scan now exits 0.

## What is in the rollout

- `scripts/comment_policy.py`: default-deny Python comment policy with tool directives, task markers with owners/tickets/links, complete license headers, security notes, encoding cookies, and referenced workarounds.
- `scripts/lint_changed.py`: changed/staged runner. New and modified Python are strict by default. It skips vendored/generated paths and runs Ruff only when installed.
- `hooks/comment_policy_hook.py`: post-edit findings for the agent; fail open.
- `skills/code-comments/SKILL.md`: workflow and allowlist.
- `docs/factory/code-comments.md`: `CODE-COMMENT-001`.
- `.githooks/pre-commit`: staged strict check.
- `make lint-files`: strict changed-file report.
- `make check-comment-policy`: strict changed-file gate.
- `.github/workflows/code-comments-check.yml`: required `code-comments` job for PRs and `main`.

## Verification

- `make test-comment-policy`: 22 tests pass across the policy, changed-file runner, and hook.
- `make lint-files` and `make check-comment-policy`: pass after the cleanup.
- Repo-wide `python3 scripts/comment_policy.py $(git ls-files '*.py')`: exit 0.
- Hook smoke test: a low-value comment produces `COMMENT POLICY FINDINGS`; a clean/no-op file produces no output.
- GitHub Actions: the `code-comments` job runs the unit tests, strict changed-file gate, and repo-wide scan.

## Limitations

- Python-only. No shell, YAML, JS/TS, Go, or Rust policy yet.
- The allowlist is pattern-based, not semantic; a loaded workaround without a ticket/link triggers a finding.
- Task markers require an owner, ticket, or link; the policy bans a bare marker with no context.
- No automatic comment deletion; cleanup is explicit and reviewable.
- Ruff/shellcheck/yamllint are not installed in this environment, so the pilot does not exercise them.

## Next step

Merge this PR, set `code-comments` as a required status check on `main` with admin bypass retained, then add per-language policies only where a parser and test coverage exist.