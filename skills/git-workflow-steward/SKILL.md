---
description: Use when starting, branching, stacking, merging, or cleaning up Git work in the factory repo. Enforces trunk-based flow, conventional commits with gitmoji, gh-stack, clean worktrees, and safe cleanup.
name: git-workflow-steward
---

# Git workflow steward

## Use when

- Starting a task and need a clean primary worktree and a task worktree.
- Creating or reordering a stack of branches and PRs.
- Merging PRs in chronological order, cleaning up branches/worktrees, or enforcing commit/branch rules.
- Auditing why a clean-start or clean-finish check failed.

## Inputs

- Repo root, current branch, `git status --porcelain`, `git worktree list --porcelain`.
- PR/stack state from `gh stack view` and `gh pr view`.
- The requested merge order: chronological unless the user explicitly says dependency order.
- Security status from `gh secure status` / `gh secure --dry-run`.

## Core rules

1. Primary trunk is `main`. Task worktrees are `../the-a-team.worktrees/<branch>`; nested branch names create nested paths.
2. Start clean: no uncommitted tracked changes, no unexpected untracked files, no stale task worktrees. If dirty, stop and ask; never discard work.
3. Branch names: `feat/...`, `fix/...`, `chore/...`, `docs/...`, `refactor/...`, `test/...`, `ci/...`, `perf/...`, with a short kebab slug.
4. Commits: conventional type plus optional scope, subject, and optional gitmoji after the type. Example: `feat: ✨ add profile page`. Breaking: `feat!: ✨ ...` plus `BREAKING CHANGE:`.
5. PR titles match the intended squash commit. Merge with squash only. After merge, verify the head branch is gone; if it remains, delete only when safe (no open child PR, no post-merge commits, not protected/long-lived), otherwise flag and hand off. In a stack, defer deletion until the stack is complete.
6. Solo PRs may self-merge after green checks, self-review, and no unresolved threads. High-risk changes still need a human reviewer or explicit approval.
7. Use `gh-stack` for a stack. `gh stack merge <pr>` merges all members up to that PR; call it once per PR in bottom-up order for per-PR merges. `gh stack sync`/`gh stack rebase` reconciles the next layer.
8. Chronological order means branch creation/ref order from oldest to newest. If a merge conflicts or a check fails, stop and report; do not force or bypass.
9. `gh-secure`: run `status` and `--dry-run` first. Apply only with explicit approval. Private/internal repositories may fail branch protection, vulnerability reporting, or Code Scanning; record the failure and manual next steps.
10. Cleanup: after the final merge, verify PRs merged, delete remote branches, remove task worktrees, delete local branches, fetch/prune, update `main`, and verify clean status. If not fully merged, leave a handoff note and keep the primary clean.

## Workflow

1. `python3 scripts/git_workflow.py check --repo .` in the primary. Fix or report any error.
2. Create the task worktree: `../the-a-team.worktrees/<branch>`. Reuse a clean existing worktree; do not steal a dirty one.
3. Install hooks: `make install-git-hooks`. Commit-msg and pre-push guardrails are active.
4. Build the stack in chronological order. Use `gh stack init`/`gh stack link` for existing branches; `gh stack submit` to push/create/update PRs; `gh stack view` to verify order.
5. Run `gh pr checks <pr>` for every PR. Do not merge a red or pending check.
6. Merge one PR at a time with `gh stack merge <pr> --merge-method squash --yes`, starting at the bottom. After each merge, run `gh stack sync` or `gh stack rebase` if the next layer needs reconciliation.
7. After the final merge, verify all PRs are `MERGED` and their head branches are gone. Safe-delete any remaining branch only when there is no open child PR and no post-merge work; otherwise flag it. Then remove task worktrees, delete local branches, `git fetch --prune`, fast-forward `main`, and re-run `git_workflow.py check` and `make check-merged-branches`.
8. If blocked, stop. Leave the primary clean and write a handoff note with the blocked PR, reason, and next action.

## Hooks and guards

- `.githooks/commit-msg` rejects non-standard subjects and subjects without a gitmoji.
- `.githooks/pre-push` blocks direct trunk pushes and non-standard branch names.
- `make git-check` runs the local clean/branch/worktree guard and the local branch-hygiene check.
- `make check-merged-branches` audits merged PR head branches; the `merged-branch-cleanup` workflow runs post-merge and daily.
- `make git-check-pr` runs the PR checkout guard used by CI.
- `make install-git-hooks` sets `core.hooksPath=.githooks`.
- The Hermes hook reports clean/dirty state, stack order, and cleanup tasks. It never deletes remote refs or discards work automatically.

## Output

Use a `## Git workflow result` section with: start state, stack order, PR numbers, check results, merge order, cleanup state, residual risk, and next action. Keep it decision-oriented and concise.