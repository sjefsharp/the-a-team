# the-a-team

Source workspace for a software factory that turns a product/use-case specification into a maintained digital product. Products are independent deployables, not one monolith.

## Status

Skeleton: factory operating documentation is in place under `docs/factory/`; no product code yet. ADR-0001 (monorepo with independent product deployables) is accepted, and the charter/ownership package was approved by the human principal on 2026-12-16. A DDD-lite foundation is in place under `docs/domain/` for the team workspace and future product domains. Pilot intake is deferred pending a real use case; the web use case is intentionally later.

## Agent governance

Root/child `AGENTS.md` files define agent behavior; `docs/factory/agents-map.md` maps them; `scripts/check_agents_md.py` validates hierarchy/format. Run `make check-agents` locally and rely on the required CI check for authoritative enforcement.

## Read in order

1. `docs/factory/CHARTER.md`
2. `docs/factory/OWNERSHIP.md`
3. `docs/factory/OPERATING-MODEL.md`
4. `docs/factory/adr/0001-monorepo-factory.md`
5. `docs/factory/adr/0003-capability-mapping-and-profile-autonomy.md`
6. `docs/factory/capability-map.md` — capability registry, scanner, proposal, and T0/T1/T2 policy.
7. `docs/domain/` — DDD-lite scope, discovery brief, provisional context map, and canonical term register.
8. `docs/factory/language.yaml`
9. `docs/products/README.md`
10. `docs/factory/SPEC-DRIVEN-PROCESS.md` and `docs/factory/spec-template.md` — specification-before-code process, versioned spec template, change flow, and acceptance mapping.
11. `docs/factory/REQUIREMENTS.md` and `docs/factory/requirements-template.md` — requirements quality, templates, traceability, and validation.
12. `docs/factory/PRODUCT-ENGINEERING.md` and `docs/factory/product-engineering-example.md` — product engineering capability decision, design/implementation workflow, accessibility/responsive checks, and traceability.
13. `docs/factory/ARCHITECTURE-GOVERNANCE.md` — architecture principles, ADR and technical-contract governance, quality attributes, fitness functions, and traceability.
14. `docs/factory/BDD.md` — Behavior-Driven Development scenario format, Given/When/Then steps, requirements-to-evidence traceability, and validation.
15. `docs/factory/TDD.md` — test-driven development loop, test tiers, requirements-to-evidence traceability, and validation.
16. `docs/factory/PDD.md` — proof-driven development evaluation scoping, PDD IDs, conclusions, and validation.
17. `docs/factory/INDEPENDENT-VERIFICATION.md` — independent review route, self-merge limits, risk-based quality gates, and auditable acceptance evidence.
18. `docs/factory/PR-ARTIFACTS.md` — pull request artifact sources and lifecycle, privacy constraints, and evidence schema.
19. `docs/factory/PR-DESCRIPTIONS.md` — concise accessible visual-first PR description template with impact, risk, validation, residual risk, rollback, and compliance-checklist guidance.
20. `docs/factory/AGENT-CUSTOMIZATION.md` — agent customization architecture for structuring, versioning, governing, discovering, composing, and distributing customizations.
21. `docs/factory/AGENT-EVALUATION.md` — agent evaluation and continuous improvement: evaluation plan, metrics, drift/conflict detection, evidence retention, and review gate.
22. `docs/factory/END-TO-END-PILOT.md` — minimal end-to-end factory validation pilot protocol, evidence bundle, cost/time record, and review gate.

## Current focus

Maintain the DDD-lite foundation, the capability registry, and the factory skeleton. The capability steward is T0 propose-only; no profile is created automatically. When a real use case is chosen, select one product archetype and write the product brief with acceptance criteria and risk gates, then run one pilot end-to-end in a non-production environment. The web use case is intentionally later.

## Working rules

- Specification before code.
- Versioned templates; pin the template/version in the product spec.
- No build artifacts, secrets, or production data in the repository.
- Independent review before acceptance; high-risk/irreversible actions need human approval.
- Every edit through a worktree/PR with required review; no direct pushes to `main`.