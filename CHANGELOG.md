# Changelog

All notable changes to this factory workspace are recorded here. Format follows Keep a Changelog. Versions follow Semantic Versioning.

## [Unreleased]

### Added

- Trunk-based workflow with conventional commits and gitmoji, conventional branches, `gh-stack` stacks, squash merges, chronological per-PR merges, and clean start/end worktrees.
- Task worktrees under `../the-a-team.worktrees/<branch>`.
- `git-workflow-steward` skill, `docs/factory/git-workflow.md`, and `scripts/git_workflow.py` guardrails.
- `commit-msg` and `pre-push` repository hooks, plus a GitHub Actions workflow check.
- Repository made public; `gh secure status` reports all six features enabled. Secret scanning base plus push protection, CodeQL setup, and branch protection with 0 approving reviews were configured; earlier private-repo failures are superseded.
- Branch protection requires ten stable status checks after workflow jobs were renamed to unique names.
- Added `docs/factory/sonarqube-cloud.md` for SonarQube Cloud Free automatic analysis; the GitHub check is `SonarCloud Code Analysis`.
- Fixed the open SonarQube findings: CLI path restrictions, git cwd execution, pinned/binary-only PyYAML installs, a redundant conditional, and backtracking-prone regexes; added regression tests.
- Removed the remaining regexes from `check_agents_md.py` and dropped `--base` from `doc_drift.py` so branch scope always uses `origin/main`; this removes the tainted git argv and the remaining SonarQube finding.
- Added the free/OSS/free-to-use software policy, inventory, per-agent paid-provider ledger, CI check, and tests. ChatGPT is allowed only as a recorded per-agent exception, not a default/global provider.
- Added `ROOT-SW-001` to `AGENTS.md` and a pending TODO for named-agent ChatGPT setup.
- Security baseline notes for branch protection, private vulnerability reporting, and Code Scanning that could not be enabled on this private repository.
- Fixed the four open CodeQL `actions/missing-workflow-permissions` alerts by adding least-privilege `permissions: contents: read` to the capability, communication, doc-drift, and domain workflows.
- Added a start/session and PR/merge code scanning gate: `security-audit`, `check-security-alerts`, `security-gate-check.yml`, a PR template checklist, and baseline notes. The gate waits for CodeQL/Analyze analysis before judging a clean result and fails on open alerts.
- Added `ROOT-SEC-002` to `AGENTS.md` for the code scanning start/end/PR gate.
- Added progressive disclosure: a 100-line root index, 80-line child overlays, `docs/agents/README.md`, `docs/agents/contexts/factory-operations.md`, a future-context template, and extended `check_agents_md.py` with line caps, TOC/context reconciliation, and tests.
- Added `make new-context` / `scripts/new_agent_context.py` so a context scaffold updates the card, index, root table, context map, and docs manifest in one run and fails closed on the 100-line root cap; added `FACTORY-CTX-001` / `PROD-CTX-001` and PR-template checks.
- Added PR comment closure: `make check-pr-comments PR=NUMBER`, GraphQL thread-resolution audit, `FACTORY-CM-001` / `PROD-CM-001`, a PR-template checkbox, and fixes for manifest pre-write validation, manifest owner propagation, creation-only context wording, and Make free-form value quoting.
- Added the AGENTS.md root budget workflow: `scripts/agents_budget.py`, `scripts/validate_root_proposal.py`, `skills/agents-md-budget`, `hooks/agents_md_budget.py`, `make budget`, `make check-root-proposal`, and `make test-agents-budget`. The hook blocks context creation at the 100-line cap and reminds the agent at 99 lines; proposals must preserve rule IDs and labels before human review.
- Added the research-gate trial: `skills/research-gate`, `hooks/research_gate_hook.py`, `scripts/research_eval.py`, `scripts/context7_probe.py`, `docs/factory/research-gate.md`, `docs/factory/research-gate-trial.md`, `make test-research-gate`, and capability/manifest entries. The six-case trial matched expected research need 6/6, with no false positives after tightening the keyword list; Context7 works as a stateless MCP endpoint for `/yaml/pyyaml` without an API key. The hook is enabled in the global `pre_llm_call` config as a trigger-only reminder.
- Added the Python code-comments pilot: `scripts/comment_policy.py`, `scripts/lint_changed.py`, `hooks/comment_policy_hook.py`, `skills/code-comments/SKILL.md`, `docs/factory/code-comments.md`, `make test-comment-policy` / `lint-files` / `check-comment-policy`, a warn-mode `.githooks/pre-commit` check, and capability/manifest entries. Baseline: 14 low-value comments in 5 Python files; new files are strict, modified legacy files warn. The pilot is intentionally small and not yet a global cleanup.
- Strict rollout: removed all 14 legacy low-value comments, made changed/new Python strict by default, switched pre-commit and `make lint-files` to strict, and added `.github/workflows/code-comments-check.yml` with the required `code-comments` job.
- Added the 10-task ambitious-goals quality pilot: 5 contract and 5 standard tasks, 10/10 focused tests/lint, 5/5 contract completion, 10/10 structural options, 0 escaped defects, 0 material rollback burden, and contract duration equal or lower. Decision: keep the contract, keep shadow, and run a second pilot before activation. This is keep-with-guardrails, not full success, because structural options were equal and independent review was absent.
- Added `pilot/protocol.md`, `pilot/tasks.csv`, `pilot/results.csv`, and `pilot/summary.md` with the pre-declared metrics, per-task records, and decision rule.
- Added A-mode brief: `--brief` appends an `AMBITIOUS BRIEF` only when the message contains `[[research-complete]]` or `[[brief]]`; shadow still wins. The skill, policy, docs, and 10-test hook suite cover the trigger, dedupe, and shadow precedence.
- Added auto-reframe: `--reframe` appends an `AMBITIOUS REFRAME` block to every substantive user turn, no marker required. The hook asks the model to reframe the request in domain-specific terms and apply the ambition contract; it cannot rewrite the user's text. Hook tests are 12, including no-marker and dedupe coverage. The installed hook is in `--reframe` mode.
