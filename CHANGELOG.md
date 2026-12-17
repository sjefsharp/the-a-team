# Changelog

All notable changes to this factory workspace are recorded here. Format follows Keep a Changelog. Versions follow Semantic Versioning.

## [Unreleased]

### Added

- Trunk-based workflow with conventional commits and gitmoji, conventional branches, `gh-stack` stacks, squash merges, chronological per-PR merges, and clean start/end worktrees.
- Task worktrees under `../the-a-team.worktrees/<branch>`.
- `git-workflow-steward` skill, `docs/factory/git-workflow.md`, and `scripts/git_workflow.py` guardrails.
- `commit-msg` and `pre-push` repository hooks, plus a GitHub Actions workflow check.
- `gh-secure` baseline: Dependabot confirmed enabled; secret scanning push protection reported enabled by `gh-secure` but still shown as not enabled by status; branch protection, private vulnerability reporting, and Code Scanning failed on this private repository.
- Security baseline notes for branch protection, private vulnerability reporting, and Code Scanning that could not be enabled on this private repository.