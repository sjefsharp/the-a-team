---
id: factory-core
scope: "factory/**"
owner: factory-owner
status: active
---

# Factory core — AGENTS.md

Root `AGENTS.md` rules apply. This file applies to `factory/**`.

## Context index

- `/docs/agents/README.md` for bounded-context cards.
- `/docs/agents/contexts/factory-operations.md` for current context guidance.

## Normative rules

### FACTORY-TPL-001 — Template/version changes
- **Trigger:** When changing `factory/templates/**`, generated outputs, or template manifests.
- **Action:** The agent MUST update the template version/manifest and add or upgrade a test fixture. MUST NOT change generated output without a version/upgrade note.
- **Expected outcome:** Template changes are reproducible, tested, and traceable to a version.
- **Verification:** Template/build tests; diff/review.
- **Enforcement:** deterministic CI + human review for breaking changes.

### FACTORY-SEC-001 — Secrets/artifacts
- **Trigger:** When changing CI, secrets, artifacts, or production/data access.
- **Action:** The agent MUST NOT commit secrets, build artifacts, or production data. MUST use the repository's secret/environment mechanisms.
- **Expected outcome:** No sensitive/binary data enters the repository; access is scoped and auditable.
- **Verification:** Secret/artifact scans; CI; review.
- **Enforcement:** deterministic CI + human review for production access.

### FACTORY-REL-001 — Independent releases
- **Trigger:** When changing factory core, templates, or shared packages.
- **Action:** The agent MUST preserve independent release/upgrade paths and document impact on products.
- **Expected outcome:** Products can be upgraded without forced synchronized releases; impact is explicit.
- **Verification:** Release/upgrade plan; tests; review.
- **Enforcement:** human/agent review + CI where objective.

### FACTORY-GIT-001 — Trunk-based Git workflow
- **Trigger:** When starting a task, creating branches/stacks, committing, pushing, opening/merging PRs, or cleaning up worktrees.
- **Action:** The agent MUST start from a clean `main` worktree, use `../the-a-team.worktrees/BRANCH`, use conventional branches/commits with gitmoji, use `gh-stack` for stacks, merge in the user-specified order (chronological by default), squash merge, and clean up after the final merge. MUST run `make clean-worktrees` and `make check-clean` after the final merge, then `make git-check`; MUST NOT discard work, force-push, delete a remote branch with an open child PR, or bypass checks without explicit approval.
- **Expected outcome:** A clean start, a reviewable stack, green checks, and a clean finish with no stale branches/worktrees.
- **Verification:** `make git-check`, `make git-check-pr`, `make test-git-workflow`, `gh stack view`, PR checks, and final `git status --porcelain`.
- **Enforcement:** deterministic hooks/CI + human review for high-risk deletions, tags, or security changes.

### FACTORY-CAP-001 — Capability mapping and profile creation
- **Trigger:** When adding/removing profiles, bots, agents, skills, hooks, tools, or capability decisions; or when a request needs a capability not currently mapped.
- **Action:** The agent MUST update `docs/factory/capability-map.yaml`, run `make check-capability`, and record a decision with demand/evidence, assets checked, gap type, minimal fix, risk, autonomy tier, approval, owner, and rollback. MUST reuse existing assets before creating a profile. MUST NOT create or modify a profile with credentials, external access, production tools, or meaningful cost without explicit human approval. Under T0, MUST NOT create; under T1, only a low-risk internal profile after a dry run and notification.
- **Expected outcome:** Capability changes are auditable, minimal, and within the approved autonomy policy.
- **Verification:** `make check-capability`; registry/generated-map freshness; tests; review; approval record where required.
- **Enforcement:** deterministic CI + human review for T2/high-risk creation.

### FACTORY-CTX-001 — Bounded-context changes
- **Trigger:** When adding a bounded context or agent card.
- **Action:** The agent MUST use `make new-context NAME=KEBAB-CASE SCOPE='PATH/GLOB' OWNS='RESPONSIBILITIES' PUBLISHES='CONTRACTS' CONSUMES='EXTERNAL CONTRACTS'` (or the equivalent script) and MUST NOT hand-edit the card, index, root table, context map, or manifest separately. MUST run `make check-agents` and open a PR. Removal or rename requires a separate migration/review; `make new-context` is creation-only.
- **Expected outcome:** The context scaffold and all indexes reconcile; the checker and CI pass.
- **Verification:** `make new-context`, `make check-agents`, PR checks.
- **Enforcement:** deterministic CI + architect/factory-owner review for context-map semantics.

### FACTORY-CM-001 — PR comment closure
- **Trigger:** Before merge, or when Codex or a reviewer posts PR comments.
- **Action:** The agent MUST run `make check-pr-comments PR=NUMBER`; MUST resolve or reply to every review thread; MUST NOT merge with unresolved Codex comments; a decline needs a rationale; MUST re-run after the latest push. Removal or rename of a context requires a separate migration/review; `make new-context` is creation-only.
- **Expected outcome:** No PR merges with unresolved review threads; Codex findings are addressed or explicitly declined.
- **Verification:** `make check-pr-comments PR=NUMBER`, native conversation resolution, PR checks.
- **Enforcement:** native ruleset/branch protection + pre-merge script + review.

### FACTORY-GOAL-001 — Delusionally ambitious goals
- **Trigger:** When a work goal, plan, refactor, performance target, deletion, reliability change, or product-design request is being made.
- **Action:** The agent MUST use `skills/ambitious-goals/SKILL.md` before planning and MUST output the six-line ambition contract: ambition, baseline/metric, structural move, smallest experiment, proof, and non-goals/stop. If the hook is in `--reframe` mode, the appended `AMBITIOUS REFRAME` is an operating reminder to reframe the request in domain-specific terms before planning; the six-line contract is still required. If the hook is in `--brief` mode and the turn carries `[[research-complete]]` or `[[brief]]`, the appended `AMBITIOUS BRIEF` is an operating reminder; the six-line contract is still required before planning. MUST NOT claim a 10x/100x improvement without a baseline and metric. MUST require an outside check and a rollback/non-goals path. MUST stop and ask for approval on destructive, external, production, or irreversible actions under `ROOT-SEC-001`.
- **Expected outcome:** The goal is pursued at an ambitious scale while staying falsifiable, reversible where possible, and accountable.
- **Verification:** `make test-ambitious-goals` (includes brief-mode tests); skill/hook tests; PR review; pilot metrics before active hook injection.
- **Enforcement:** hook reminder in shadow or brief mode, review, and CI where applicable.