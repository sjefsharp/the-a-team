# Git workflow

Trunk-based development with short-lived branches, stacked PRs, squash merges, and clean start/end. The default merge order is chronological: oldest branch first. Use dependency order only when the user explicitly asks for it.

## Start clean

1. In the primary trunk worktree `../the-a-team`, run:
   ```sh
   git status --porcelain
   git fetch --prune
   git switch main
   git pull --ff-only
   git worktree list
   ```
2. If the primary is dirty or has unexpected untracked files, stop and ask. Do not discard work.
3. Create a task worktree:
   ```sh
   mkdir -p ../the-a-team.worktrees/factory
   git worktree add ../the-a-team.worktrees/<branch> <branch>
   ```
   For `feat/profile-page`, the path is `../the-a-team.worktrees/feat/profile-page`.
4. Install hooks: `make install-git-hooks`.
5. Run baseline checks and record the start commit.

A clean worktree means: clean tracked/untracked status in the primary, no stale task worktrees, and no unmerged task branch. Ignored build artifacts can be okay. A parked PR is acceptable only with a handoff note.

## Branches and commits

- Branch: `feat/...`, `fix/...`, `chore/...`, `docs/...`, `refactor/...`, `test/...`, `ci/...`, or `perf/...`, with a short kebab slug.
- Commit: conventional type plus optional scope and subject, with gitmoji after the type.
  - `feat: ✨ add profile page`
  - `fix: 🐛 correct worktree cleanup`
  - `docs: 📝 add git workflow`
- Breaking: `feat!: ✨ change ...` plus `BREAKING CHANGE:`.
- PR title matches the intended squash commit. PR body covers what, why, tests, risk, rollback, and changelog/version impact.
- Merge with squash only. Solo PRs may self-merge after green checks, self-review, and no unresolved threads. High-risk changes still need a human reviewer or explicit approval.

## Stacks with gh-stack

`gh-stack` requires `gh` v2.0+ and Git 2.36+. It stores stack metadata in `.git/gh-stack` and shares it across linked worktrees. It does not create or remove worktrees; dirty, busy, missing, or changed owners stop rebase/sync.

```sh
gh stack init --base main <bottom> <next> <top>
gh stack view
gh stack submit --auto --open
gh stack sync
gh stack rebase
gh stack merge <pr> --merge-method squash --yes
```

- Stack order is bottom-to-top: the bottom is closest to `main`.
- `gh stack merge <pr>` merges all members up to and including that PR in one all-or-nothing operation. Call it once per PR from the bottom up for per-PR merges.
- After each merge, use `gh stack sync` or `gh stack rebase` to reconcile the next layer. `gh stack sync --prune` only after the stack is complete.
- If order is ambiguous or a merge conflicts, stop. Do not force, bypass checks, or invent a base branch.
- Delete a remote branch after merge only when it has no open child PR. In a stack, defer deletion until the stack is complete, then delete the set.

## Chronological sweep

1. List local branches excluding `main`, oldest first by ref/creation date.
2. For each, record merged/unmerged, commits, PR, worktree, dirty state, and base relationship.
3. Keep related branches in one stack only when they form a dependency chain. Unrelated branches stay separate; do not create an artificial stack.
4. Create/update PRs in chronological order. If a branch has no commits or no work, clean it up after confirmation instead of opening a PR.
5. Merge bottom-up with `gh stack merge <pr> --merge-method squash --yes`.
6. After the final merge, verify all PRs are `MERGED`.
7. After the final merge, verify all PRs are `MERGED` and their head branches are gone. Safe-delete any remaining branch only when there is no open child PR and no post-merge work; otherwise flag it. Then remove task worktrees with `make clean-worktrees`, delete local branches, `git fetch --prune`, fast-forward `main`, and re-run `make check-clean`, `make git-check`, and `make check-merged-branches`.
8. If any step is blocked, stop and leave a handoff note. Do not force.

## Post-merge branch verification

Run `make check-merged-branches` (all merged PRs) or rely on the `merged-branch-cleanup` workflow (post-merge and daily). The check flags a merged PR whose head branch still exists. A branch is safe to delete only when the PR is merged, there is no open child PR, the branch has not advanced past the PR head, and it is not protected/long-lived. Otherwise flag it for inspection or a handoff note; do not force-delete.

A green PR check does not prove branch cleanup. Branch deletion is a separate cleanup invariant.

## Security baseline

Run before or alongside the workflow:

```sh
gh secure status --repo sjefsharp/the-a-team
gh secure --repo sjefsharp/the-a-team --yes --dry-run
```

Apply only after review and explicit approval. See `docs/factory/security-baseline.md` for the current result and manual next steps. Private/internal repositories may not support branch protection, private vulnerability reporting, or Code Scanning; record failures instead of pretending they are enabled.

## Cleanup and checks

```sh
python3 scripts/git_workflow.py check --repo .
make git-check-pr
```

`git_workflow.py check` validates the primary clean state, `main` checkout, branch names, and expected worktree paths. `check-pr` validates a clean PR checkout and branch name. Hooks block non-standard commit subjects and direct trunk pushes.

## Boundaries

- Worktrees do not isolate processes, ports, databases, or credentials.
- Squash merge loses individual branch commits; the PR retains them.
- Hooks can be bypassed; CI and branch protection are the enforcement backstop.
- Never delete a remote branch while a worktree still uses it or an open child PR depends on it.