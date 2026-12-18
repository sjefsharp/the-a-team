# Code-comments pilot

Date: 2026-12-18  
Scope: Python-only `CODE-COMMENT-001` pilot. New Python files are strict; modified legacy files warn.  
Status: this branch implements the pilot; the workspace has the hook installed and allowlisted, and main deployment follows merge.

## Baseline

`python3 scripts/comment_policy.py $(git ls-files '*.py')` reports 14 low-value comments in 5 files:

- `hooks/research_gate_hook.py` — 1
- `scripts/doc_drift.py` — 3
- `scripts/new_agent_context.py` — 1
- `scripts/plain_language_hook.py` — 3
- `scripts/text_lint.py` — 6

These are legacy warnings, not a reason to block the pilot. The new pilot files pass strict mode.

## What is in the pilot

- `scripts/comment_policy.py`: default-deny Python comment policy. Allows tool directives, actionable task markers with owner/ticket/link, license/SPDX text, security notes, shebang/encoding, and fail-open parser errors.
- `scripts/lint_changed.py`: changed-file runner. New files are strict; modified files warn. Skips vendored/generated paths. Runs ruff only when installed.
- `hooks/comment_policy_hook.py`: post-edit findings for the agent; fail open.
- `skills/code-comments/SKILL.md`: workflow and allowlist.
- `docs/factory/code-comments.md`: `CODE-COMMENT-001`.
- `.githooks/pre-commit`: staged warn-mode check.
- `make lint-files`: repo-wide warn report.
- `make check-comment-policy`: strict new-file/changed-file gate.

## Verification

- `make test-comment-policy`: 21 tests pass across the policy, changed-file runner, and hook.
- `make lint-files`: passes; the pilot files introduce no new low-value comments.
- `make check-comment-policy`: passes for this branch.
- Hook smoke test: a low-value comment produces `COMMENT POLICY FINDINGS`; a clean/no-op file produces no output.

## Limitations

- Python-only. No shell, YAML, JS/TS, Go, or Rust policy yet.
- The allowlist is pattern-based, not semantic; a loaded workaround without a ticket/link triggers a finding.
- Task markers require an owner, ticket, or link; the policy bans a bare marker with no context.
- No automatic comment deletion; cleanup is explicit and reviewable.
- Ruff/shellcheck/yamllint are not installed in this environment, so the pilot does not exercise them.

## Next step

Review the 14 legacy comments and clean the highest-noise ones in a follow-up PR. After that, flip modified legacy files to strict, add per-language policies, and wire a required CI check.