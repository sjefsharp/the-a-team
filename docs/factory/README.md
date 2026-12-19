# Software Factory — Documentation

This repository is the source workspace for a software factory that produces digital products — websites, mobile apps, APIs/backend services, data/AI systems, integrations, and internal tools — depending on the use case.

## Scope

- In scope: first-party factory code, templates, product workspaces, schemas, docs, ADRs, factory language, and portfolio/operating records.
- Not in scope: build artifacts, secrets, production data, third-party assets, or external systems’ own repositories. Those have their own storage/access/lifecycle rules.
- The repository is a monorepo with independent product/deployable boundaries, not one universally deployed monolith.

## Status

Initial skeleton, approved by the human principal on 2026-12-16. No product code yet. A DDD-lite foundation is in place under `docs/domain/` for the team workspace and future product domains. A capability-mapping steward is in place with T0 propose-only autonomy; T1/T2 are defined for bounded or approval-gated creation. Pilot intake is deferred pending a real use case; the web use case is intentionally later. The factory owner, operating model, ownership, ADRs, and language seed are in place.

## Authority / reading order

1. `CHARTER.md` — purpose, principles, lifecycle, non-goals.
2. `OWNERSHIP.md` — roles, decision rights, edit rights, high-risk rules, escalation.
3. `OPERATING-MODEL.md` — stages, gates, artifact contracts/handovers, template/release strategy.
4. `adr/0001-monorepo-factory.md` — the architectural decision and consequences.
5. `adr/0003-capability-mapping-and-profile-autonomy.md` — capability mapping, T0/T1/T2, and creation policy.
6. `capability-map.md` — generated capability registry, scanner, proposal, and register workflow.
7. `../domain/README.md` — DDD-lite scope, discovery brief, provisional context map, and canonical term register.
8. `agents-map.md` and `agents-md-authoring.md` — AGENTS.md hierarchy and authoring/review.
9. `agents-md-budget.md` — root budget detector, proposal validator, and hook setup.
10. `language.yaml` — factory-level terms.
11. `communication.md` — clear-language, AI-slop, and structured next-action defaults.
12. `git-workflow.md` — trunk-based flow, stacked PRs, `gh-stack`, chronological merges, worktree cleanup, and guardrails.
13. `security-baseline.md` — applied and blocked `gh-secure` features, plan limits, and manual next steps.
14. `sonarqube-cloud.md` — SonarQube Cloud Free decision, automatic-analysis check, and Free-plan limits.
15. `software-policy.md` — free/OSS/free-to-use policy, paid exceptions, and the per-agent ChatGPT rule.
16. `software-inventory.yaml` and `agent-provider-exceptions.yaml` — approved software inventory and paid-provider ledger.
17. `docs/products/` — product-spec and per-product language templates.
18. `docs-manifest.json` and `skills/doc-drift-steward/SKILL.md` — read-only documentation-drift phase 1.
19. `todo-chatgpt-providers.md` — deferred named-agent ChatGPT setup and fill-in template.
20. `docs/agents/README.md` and `docs/agents/contexts/` — progressive-disclosure index and bounded-context agent cards.
21. `research-gate.md` and `research-gate-trial.md` — triggered research policy, six-case trial, Context7 check.
22. `code-comments.md` — `CODE-COMMENT-001`, Python comment pilot, linter/hook/pre-commit design.
23. `code-comments-trial.md` — baseline, test results, limitations, and next ratchet step.
24. `ambitious-goals.md` and `ambitious-goals-pilot.md` — ambition contract, speed/altitude/depth/range ladder, guardrails, mechanism pilot, and quality pilot design.
25. `ambitious-goals` skill and `ambition_hook.py` — six-line contract, ambient reminder, A-mode brief after research/framing, and 10-case mechanism pilot.
26. `ambitious-goals-execution-plan.md` — temporary execution checklist for the capability improvement plan; removed in its final acceptance PR.
27. `profile-hooks.md` — design for per-profile hook inheritance; implementation is a separate approved change.
28. `REQUIREMENTS.md` — requirements engineering scope, template, quality checks, traceability, and validation.
29. `SPEC-DRIVEN-PROCESS.md` — specification-before-code process, versioned spec template, change flow, acceptance mapping, and validation.
30. `PRODUCT-ENGINEERING.md` — product engineering capability decision, design/implementation workflow, accessibility/responsive checks, and traceability.
31. `ARCHITECTURE-GOVERNANCE.md` — architecture principles, ADR and technical-contract governance, quality attributes, fitness functions, and traceability.
32. `BDD.md` — Behavior-Driven Development scenario format, Given/When/Then steps, requirements-to-evidence traceability, and validation.
33. `TDD.md` — test-driven development loop, test tiers, requirements-to-evidence traceability, and validation.
34. `PDD.md` — proof-driven development evaluation scoping, PDD IDs, conclusions, and validation.
35. `INDEPENDENT-VERIFICATION.md` — independent review route, self-merge limits, risk-based quality gates, and auditable acceptance evidence.
36. `PR-ARTIFACTS.md` — pull request artifact sources and lifecycle, privacy constraints, and evidence schema.
37. `PR-DESCRIPTIONS.md` — concise accessible visual-first PR description template with impact, risk, validation, residual risk, rollback, and compliance-checklist guidance.
38. `AGENT-CUSTOMIZATION.md` — agent customization architecture for structuring, versioning, governing, discovering, composing, and distributing customizations.
39. `AGENT-EVALUATION.md` — agent evaluation and continuous improvement: evaluation plan, metrics, drift/conflict detection, evidence retention, and review gate.
40. `END-TO-END-PILOT.md` — minimal end-to-end factory validation pilot protocol, evidence bundle, cost/time record, and review gate.

Do not treat generated docs as canonical; edit the source and regenerate.

## Documentation drift — phase 1

Phase 1 is read-only. `docs-manifest.json` maps documentation to sources/triggers; `scripts/doc_drift.py` scans git changes; hooks write reports to `~/.hermes/state/doc-drift/`; `skills/doc-drift-steward` routes proposals for owner/agent review. Run:

```sh
python3 scripts/doc_drift.py --repo . --scope worktree --format md
make doc-drift
make test-doc-drift
```

CI runs the unit tests and prints a read-only report; it does not fail on candidates by default.

Do not auto-edit or auto-merge from phase 1. Session-data curation is a separate privacy-gated lane.

## Communication and AI-slop guardrails

Human-facing answers, docs, and artifacts use the contract in `communication.md`: bottom line first, plain language, one main ask or next step, short structured next-action lists for instructions/follow-ups, and no fabricated citations. The linter is a triage aid, not an AI detector or quality guarantee. Structured next-action communication is a clarity default for instructions/follow-ups; do not label or infer ADHD.

Run:

```sh
make test-communication
make text-lint
```

`make test-communication` runs the linter and hook tests. `make text-lint` prints a report for `docs/factory/communication.md`. High-severity findings block publication by default in CI; warnings are review signals. Hook corrections happen on the next turn and are capped at two; shell hooks do not reliably rewrite the current answer.

## Capability mapping and profile autonomy

The capability steward maps work and demand to profiles, skills, hooks, tools, and processes; proposes a minimal fix when a gap exists; and creates profiles only within an autonomy tier. Default is T0 propose-only. T1 allows bounded low-risk internal creation after a dry run. T2 and high-risk cases, including credentials, external access, production tools, and meaningful cost, require explicit human approval.

The canonical registry is `docs/factory/capability-map.yaml`; `docs/factory/capability-map.md` is generated. The scanner reports `unknown` when evidence is incomplete. The hook injects a mapping prompt for delegation/new-agent requests, records tool-gap candidates, and logs metadata only.

Run:

```sh
python3 scripts/capability_map.py validate --repo .
python3 scripts/capability_map.py scan --repo . --live --format md
python3 scripts/capability_map.py propose --repo . --demand "add a web deployment bot"
make check-capability
```

`make check-capability` validates the registry and generated map, runs the offline scan, and runs the scanner/hook tests. The steward does not create profiles under T0. Registering a proposal records the decision; applying it writes a backup and updates the registry.

## Software policy and paid exceptions

Use open source, free, or free-to-use software by default. Paid-only tools, paid subscriptions, and prepaid credits require a per-named-agent exception in `docs/factory/software-inventory.yaml` and `docs/factory/agent-provider-exceptions.yaml`, with approval, cost cap, and review date. Unknown license/cost/status fails.

ChatGPT may be set as a provider for a named agent through this exception. It is not a global or default provider, and the ledger is not a credential store; use the Hermes vault/environment for secrets. Per-agent setup is deferred; see `todo-chatgpt-providers.md`.

Run:

```sh
make check-software-policy
make test-software-policy
```

CI runs the same check as the `software-policy` job. After merge, add `software-policy` to the required status checks on `main`.

## Git workflow and security baseline

The factory uses trunk-based development with short-lived branches, `gh-stack` for stacked PRs, squash merges, chronological merges, and clean start/end worktrees. Task worktrees live at `../the-a-team.worktrees/<branch>`. The workflow skill and `docs/factory/git-workflow.md` define the rules; `scripts/git_workflow.py check` enforces the primary clean state, `main` checkout, branch names, and expected worktree paths. Repo hooks and CI guard commits, pushes, and PR checkouts.

Repository is public. `gh secure status` reports all six features enabled: branch protection, private vulnerability reporting, secret scanning push protection, Dependabot alerts, Dependabot security updates, and Code Scanning/CodeQL. Secret scanning base plus push protection were enabled via API after `gh-secure` left the base disabled. Branch protection allows 0 approving reviews so solo PRs can self-merge after green checks. See `docs/factory/security-baseline.md` for the exact result and next steps.

Run:

```sh
make git-check
make git-check-pr
make secure-audit
```

## Non-goals

- A single universal app generator for every possible product.
- Building every platform archetype at once.
- A separate wiki or RAG as the source of truth.
- Autonomous high-risk actions (deploy, publish, spend, delete, production-data access, external communication) without human approval.
- Importing the old repository’s domain register as canonical.
- Autonomous profile creation outside the approved T0/T1/T2 policy.
- Creating profiles for one-off tasks or style preferences without a capability gap.

## Next steps

1. Review and approve ADR-0003 and the capability registry.
2. Run `make check-capability`; keep T0 propose-only unless the human principal explicitly authorizes T1.
3. When a real use case is chosen, select one product archetype and write the product brief.
4. Create a product-spec card and pilot the factory path in non-production.
5. Add only the tooling/CI needed for that path. The web use case is intentionally later.