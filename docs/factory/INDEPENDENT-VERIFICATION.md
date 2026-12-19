# Independent Verification & Quality Gates

## Scope and standard basis

This file establishes independent verification, separation of implementation and acceptance responsibilities, risk-based quality gates, and auditable acceptance evidence for the factory. It is scoped to factory and product work; it is not a certification or a claim that every change needs every gate.

Use recognized review and quality-gate practices where applicable. No external audit service or production access is introduced by default.

## Authoritative sources

- `docs/factory/CHARTER.md` — mission, principles, lifecycle, non-goals.
- `docs/factory/OPERATING-MODEL.md` — stages, gates, artifact contracts, and handovers.
- `docs/factory/OWNERSHIP.md` — roles, decision rights, review, escalation, and change process.
- `docs/factory/SECURITY-BASELINE.md` — applied security features and limits.
- `docs/factory/SOFTWARE-POLICY.md` — free/OSS/free-to-use policy and paid exceptions.
- `docs/factory/REQUIREMENTS.md` and `docs/factory/SPEC-DRIVEN-PROCESS.md` — requirements and spec traceability.
- Generated Markdown is not canonical; edit sources and regenerate.

## Independent review route

- Implementation and acceptance are separated: the person who implements a change is not the independent reviewer for that change.
- Reviewer checks scope, ambiguity, testability, traceability, risk, and evidence before acceptance.
- No self-review-only acceptance for high-risk work. High-risk/irreversible actions also require explicit human approval under ROOT-SEC-001.
- Review decisions and threads are recorded on the PR; unresolved review comments block merge under repo rules.

## Self-merge limits

- Solo PRs may self-merge only after all required status checks are green and review threads are resolved.
- Squash merge is used; admin bypass is possible but not routine.
- Self-merge is not a substitute for independent review on high-risk changes.

## Risk-based quality gates

| Gate | Scope | Tool/Check | Required | Evidence | Approver |
|---|---|---|---|---|---|
| Build/compile | Python scripts | py_compile | yes | CI log | CI |
| Unit/validation tests | scripts/test_*.py | unittest | yes | test output | CI |
| Lint/format | changed scripts/docs | lint_changed | yes | lint output | CI |
| Communication/text | human-facing docs | text_lint | yes | report | CI |
| Security/secrets | repository | security-gate, CodeQL, GitGuardian | yes | check output | CI |
| Accessibility/performance | product changes | product-engineering/spec checks | risk-based | TEST/RUN evidence | reviewer |
| Agents/AGENTS.md | agent instructions | check-agents | yes | check output | CI |
| Doc drift | canonical docs | doc-drift | read-only | report | owner/architect |

Required means the gate must pass for merge; read-only means it reports but does not block by default; risk-based means it applies when the change touches the corresponding area.

## Acceptance evidence

Evidence IDs use `TEST-###`, `REVIEW-###`, `OBS-###`, or `RUN-###`. Evidence is auditable when it records:

| Evidence ID | Type | Source | Linked To | Status | Validator |
|---|---|---|---|---|---|
| TEST-001 | unit test | scripts/test_spec_docs.py | spec acceptance | pass | unittest |
| REVIEW-001 | independent review | PR #43 thread resolution | spec change | resolved | reviewer |
| RUN-001 | CI check run | spec-check workflow | PR #43 | SUCCESS | CI |

An acceptance criterion without an evidence ID is not met. Evidence must be machine-verifiable where practical (CI logs, test output, review thread resolution).

## Security, accessibility, performance

- Security: secret scanning push protection, Dependabot, CodeQL, and security-gate checks run on PRs; no production credentials in the repository.
- Accessibility: product changes use WCAG 2.2 AA-relevant checks where applicable (keyboard, contrast, touch targets, reflow).
- Performance: keep checks fast and deterministic; isolate slow or network-dependent checks or mark them review-only.

## Administrative overhead and reuse

- One PR per checklist item; no new audit service, profile, skill, hook, dashboard, or external service for this gate integration.
- Reuse existing Make/CI checks, unittest, requirements/spec/BDD/TDD validators, docs manifest/drift process, and review tooling.
- Add only the gate/evidence checks needed for risk-based acceptance; do not build a new compliance platform.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-independent-verification
```

This validates `docs/factory/independent-verification-example.md` with `scripts/independent_verification_docs.py` and runs the example unit tests. It checks gate matrix columns/required fields, document lifecycle status, evidence ID format, evidence status/source, and no overclaimed conclusions. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.