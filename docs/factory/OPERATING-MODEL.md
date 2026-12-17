# Operating Model

## Factory stages

| Stage | Purpose | Primary actors | Artifacts | Gates |
|---|---|---|---|---|
| Intake/product spec | Define problem, users, outcome, scope, non-goals, constraints, success metrics | Human product sponsor, factory-owner, CoS | Product brief/spec | Spec complete enough to proceed; risk/compliance flags |
| Discovery/design | Choose archetype/template, architecture, UX/data/security/ops/cost | Factory-owner, architect, platform | Design notes, ADR(s), template/version choice | Design review; risk assessment; human approval if high-risk |
| Scaffold/generate | Create a reproducible product workspace from spec + template version | SWE/platform, factory-owner oversight | Product workspace, generated source, manifest | Template/version pinned; generated content reviewable; no secret/artifact commits |
| Build/test/validate | Verify behavior, contracts, security, accessibility/performance as relevant | SWE, platform, reviewer | Tests, reports, review findings | Required checks pass; independent review; high-risk human gate |
| Deploy/release | Ship to the intended environment with rollout/rollback | Platform, factory-owner, human approver | Release notes, runbook, rollout plan | Risk-based approval; rollback tested/available; audit record |
| Operate/learn | Monitor, support, incident/feedback, product iteration | Product/operator, platform, reviewer | Metrics, incidents, feedback | Triage/ownership; improvement actions |
| Improve factory | Update templates, gates, docs, language, automation | Factory-owner, architect, CoS, reviewers | Factory ADR/template change/metrics | Factory review; backward-compat/upgrade plan |

## Product archetypes

Start with one or two; add capability packs/templates as needed.

- **Web** — website/web app, SEO/accessibility/performance, hosting/deploy.
- **Mobile** — iOS/Android or cross-platform, app store/device/offline considerations.
- **API/backend** — service/API, contracts, auth, data, scaling, ops.
- **Data/AI** — data pipelines, model/AI features, evaluation, privacy/security, observability.
- **Internal tools** — internal workflows, auth/permissions, integrations, lower external surface.

Do not build a universal generator. A product may combine archetypes; the factory should compose templates/capability packs, not force one architecture.

## Monorepo boundaries

- `factory/` — orchestrator, templates, capabilities, platform, schemas.
- `products/<slug>/` — product spec, app/workspace, tests, deploy, product docs.
- `packages/` — shared design system/SDKs/utilities.
- `tools/` — generators/validators/local tooling.
- `docs/` — factory/product documentation.
- `docs/domain/` — DDD-lite scope, discovery brief, provisional context map, canonical glossary, and generated language.

Use workspace/package boundaries, affected builds, path-based CI, CODEOWNERS, and independent release streams where possible. The factory core, templates, shared packages, and products can have different release cadences. A template change should be versioned, tested, and delivered as an upgrade path — not silently applied to every product.

## Quality gates and human checkpoints

Minimum: build, relevant tests, lint/format, security/dependency/secret scanning, and review. Add contract tests, accessibility/performance, data/privacy checks, migration/rollback tests, and environment-specific checks as relevant. Communication and AI-slop checks use `scripts/text_lint.py` and `make test-communication` as triage aids; they are not an AI detector or a quality guarantee. Documentation drift is phase 1 read-only: generate a report, route `review`-mode docs to owner/architect review, and do not auto-edit or auto-merge. Capability changes require a registry/ADR update and review; profile creation must follow the T0/T1/T2 policy and approval tier.

Human checkpoints by risk: production/public launch, auth/payments/privacy/security-critical changes, production data/migrations, spend/vendor commitments, deletion, external communication, legal/ethical commitments, public contract/API changes. Routine low-risk releases may be pre-approved by the factory-owner under a written policy.

## Language and modeling

Use DDD-lite. The current bounded context is `factory-operations` for the team workspace and factory lifecycle. Future product contexts are one per product when a real use case and domain owner exist. `docs/domain/glossary.yaml` is the canonical domain/ubiquitous language register; `docs/domain/ubiquitous-language.md` is generated. `docs/factory/language.yaml` remains the factory/team term register and is scoped differently. Do not impose one global product glossary across all products, and do not define product terms before a use case.

Run `make check-domain` to validate the register and generated file. Significant context/term/model changes need an ADR or register update.

## Capability mapping and profile autonomy

Use the capability steward for continuous mapping: capture demand/evidence, inventory profiles/skills/hooks/tools/processes, classify the gap, choose the minimal fix, and record a decision. The canonical registry is `docs/factory/capability-map.yaml`; `capability-map.md` is generated. Default autonomy is T0 propose-only. T1 permits bounded low-risk internal creation after a dry run; T2 and high-risk creation require explicit human approval. Reuse existing assets first; do not create a profile for a one-off task or style preference.

Run `make check-capability` to validate the registry, generated map, offline scan, and tests. The hook injects a mapping prompt for delegation/new-agent requests, records tool-gap candidates, and logs metadata only. No profile is created under T0.

## Metrics

Cycle time from spec to validated release; first-pass acceptance; rework/handoff defects; cost per verified outcome; change failure/rollback rate; security/privacy findings; factory/template upgrade effort; human touch rate by risk; capability gap count, reuse rate, profile creations, and cost per capability. Use these to improve the factory, not to optimize a single number.

## First pilot

The web use case is intentionally later. Maintain the factory skeleton and DDD-lite foundation until a real use case is chosen. Then choose one product archetype and one real use case. Create a product spec, select a template/version, define acceptance and risk gates, run the path end-to-end in a non-production environment, review, and document what the factory should change next. Do not build all archetypes at once.