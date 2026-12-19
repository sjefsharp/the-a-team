# Independent Verification Example — Sample Change

Name: Independent Verification Example
Version: 0.1.0
Status: draft
Owner: reviewer
Review Route: implementer != reviewer; high-risk changes need human approval
Self Merge Limit: all required checks green + unresolved review threads resolved + squash merge
Quality Gates: build, unit/validation tests, lint, communication, security, agents, doc drift
Evidence Schema: evidence ID, type, source, linked to, status, validator

This fixture is valid for `make check-independent-verification`; replace it with real gates and evidence.

## Quality gates

| Gate | Scope | Tool/Check | Required | Evidence | Approver |
|---|---|---|---|---|---|
| Build/compile | Python scripts | py_compile | yes | CI log | CI |
| Unit/validation tests | scripts/test_*.py | unittest | yes | test output | CI |
| Security/secrets | repository | security-gate, CodeQL, GitGuardian | yes | check output | CI |
| Accessibility/performance | product changes | product-engineering check | risk-based | TEST/RUN evidence | reviewer |
| Agents/AGENTS.md | agent instructions | check-agents | yes | check output | CI |

## Acceptance evidence

| Evidence ID | Type | Source | Linked To | Status | Validator |
|---|---|---|---|---|---|
| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |
| REVIEW-001 | independent review | PR #43 thread resolution | spec change | resolved | reviewer |
| RUN-001 | CI check run | spec-check workflow | PR #43 | success | CI |

## Frozen assets (validation change dry run)

| Asset | Path | Frozen | Hash | Change scope | Notes |
|---|---|---|---|---|---|
| Execution plan record | docs/factory/evolutionary-architecture-execution-plan.md | yes | pending | item 07 completion record | validated dry run |
| Software policy | docs/factory/software-policy.md | yes | pending | item 06 supply-chain section | validated dry run |

Frozen assets exclude caches, symlinks, and repo roots. A frozen path that changes invalidates the gate pass; CI and rulesets remain authoritative.

## Rollback / recovery

Remove gate template and frozen asset references; no production state affected.
