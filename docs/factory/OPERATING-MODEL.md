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

## Artifact contracts and handovers

### Artifact matrix

| Artifact | Mandatory/conditional | Owner | Authoritative source | Review/approval | Exit/handover |
|---|---|---|---|---|---|
| Product brief/spec | Mandatory at intake | Human sponsor, factory-owner | `products/<slug>/spec/product-brief.md` or equivalent approved spec | Human for scope/acceptance; factory-owner review | Scope, non-goals, acceptance, risk/handoff complete. Handover to discovery/design. |
| Design notes/ADRs | Conditional at discovery/design | Architect | `adr/` and design notes | Reviewer; human for high-risk/architecture | Archetype/template/version, architecture, data/security/ops/cost choices. Handover to scaffold/generate. |
| Template/version and product workspace/manifest | Mandatory at scaffold/generate | Factory-owner/architect for template; SWE/platform for scaffold | Template/version registry; `products/<slug>/product.yaml` or equivalent manifest | Template change: factory-owner review; scaffold: PR/reviewer | Template/version pinned, workspace/manifest generated, no secrets/build artifacts. Handover to build/test. |
| Tests, reports, review findings | Mandatory at build/test | SWE/platform; reviewer independent | Repo tests/reports, CI evidence, review findings | Required checks; independent review | Required checks pass; review approved or change requests resolved. Handover to deploy/release or remediation. |
| Release notes/runbook/rollback | Conditional at deploy/release | Platform; human approver by risk | Release notes, runbook, rollout/rollback plan | Risk-based human approval; independent review | Rollout/rollback plan and audit record. Handover to operate/learn. |
| Metrics/incidents/feedback | Mandatory at operate/learn | Operator/platform; reviewer | Metrics, incidents, feedback, improvement actions | Review/improvement gate | Triage/ownership and improvement actions. Handover to improve factory. |
| Factory ADR/template/docs/automation change | Mandatory at improve factory | Factory-owner/architect; reviewer | ADR, template/version, docs, automation, metrics | Factory review; human for high-risk/canonical changes | Decision, upgrade/backward-compat plan, verification. Handover to next improve cycle or closure. |

There are no product templates/schemas in the repo yet. When introduced, apply the versioning rules below rather than creating unversioned or `latest` templates/schemas.

### Lifecycle transitions and handovers

| Transition | Entry criteria | Exit criteria | Handover/evidence |
|---|---|---|---|
| Intake -> discovery/design | Problem, users, outcome, scope/non-goals, constraints, success metrics, risk flags are known | Design/template/version choices are recommended and accepted | Product brief ID, ADR/template recommendation, risk assessment |
| Discovery/design -> scaffold/generate | Design review and template/version choice are agreed; architecture/data/security/ops/cost choices are documented | Template/version pinned; product workspace/manifest generated and reviewable | Template/version, product workspace/manifest, design/ADR references |
| Scaffold/generate -> build/test/validate | Generated content is reviewable and no secrets/build artifacts were committed | Build, relevant tests, lint/security checks pass; review findings resolved | Test/CI evidence, review findings, change requests |
| Build/test/validate -> deploy/release | Required checks pass and independent review is approved for the risk level | Rollout/rollback plan is approved; audit record exists | Review approval, rollout/rollback plan, release audit |
| Deploy/release -> operate/learn | Release is rolled out under agreed exposure/stop conditions | Operations and monitoring are observable; incidents/feedback are triaged | Runbook, metrics/incidents/feedback, ownership |
| Operate/learn -> improve factory | Improvement actions or template/docs/automation changes are identified | Decision, verification, upgrade/backward-compat plan, and verification are recorded | ADR/metrics/change record, review approval |

### Authoritative sources and ownership

- `CHARTER.md` — mission, principles, lifecycle, non-goals.
- `OPERATING-MODEL.md` — stages, gates, artifact contracts, handovers.
- `OWNERSHIP.md` — roles, edit rights, review, escalation, change process.
- ADRs — architecture, ontology, capability-mapping, and other significant decisions.
- `docs/domain/glossary.yaml` — canonical domain/ubiquitous-language terms; generated Markdown is not canonical.
- `docs/factory/capability-map.yaml` — canonical capability registry; generated map is not canonical.
- Product spec in the product workspace — authoritative for that product’s scope/acceptance, within the factory/charter/operating model; see `SPEC-DRIVEN-PROCESS.md` for versioning, change flow, and acceptance mapping.
- Product engineering design/implementation/acceptance fixture — evidence for capability/workflow validation; see `PRODUCT-ENGINEERING.md`.
- Architecture principles, ADR/contract governance, quality attributes, and fitness functions — see `ARCHITECTURE-GOVERNANCE.md`.
- Behavior-Driven Development scenarios and requirements-to-evidence traceability — see `BDD.md`.
- Test-driven development loop, test tiers, and requirements-to-evidence traceability — see `TDD.md`.
- Proof-driven development evaluation scoping, PDD IDs, and conclusions — see `PDD.md`.
- Independent review route, self-merge limits, risk-based quality gates, and auditable acceptance evidence — see `INDEPENDENT-VERIFICATION.md`.
- Pull request artifact sources, lifecycle, privacy constraints, and evidence schema — see `PR-ARTIFACTS.md`.
- Concise accessible visual-first PR description template with impact, risk, validation, residual risk, rollback, and compliance-checklist guidance — see `PR-DESCRIPTIONS.md`.
- Agent customization architecture for structuring, versioning, governing, discovering, composing, and distributing customizations — see `AGENT-CUSTOMIZATION.md`.
- Agent evaluation and continuous improvement: evaluation plan, metrics, drift/conflict detection, evidence retention, and review gate — see `AGENT-EVALUATION.md`.
- End-to-end factory validation pilot: minimal end-to-end validation protocol, evidence bundle, cost/time record, and review gate — see `END-TO-END-PILOT.md`.
- Human principal — final authority for scope/acceptance, budget/data access, high-risk/irreversible actions, and external communication.

Generated artifacts (such as `ubiquitous-language.md`, `capability-map.md`, and agent maps) are not canonical; edit sources and regenerate. Significant changes need an ADR or register update in the same change set.

### Versioning and traceability

- Templates/schemas use immutable identifiers (`name@version` or schema ID/version). Do not use `latest`. Schema/template changes need an upgrade/migration or compatibility plan; product briefs record the pinned template/version and upgrade path.
- Product briefs use status `draft`, `approved`, or `superseded`; significant changes need an ADR or register update where terms/models change.
- Number acceptance criteria `AC-001`, `AC-002`, ... . Record evidence IDs (`TEST-001`, `REVIEW-001`, `OBS-001`, `RUN-001`, ...) in the change set or release evidence bundle. An acceptance criterion without evidence is not met.
- Traceability example: `BR-001 -> AC-001 -> TEST-001 -> REVIEW-001 -> RUN-001`. Every acceptance criterion must have at least one evidence ID; release notes and rollback/rollout records reference the relevant trace.

### Administrative overhead

- One PR per checklist item; no new system, dashboard, or service for artifact contracts. Reuse `make check-*` and the existing manifest/drift process.
- Record check runtime and review effort in the PR when a factory or template change is measured. Track PR count/review time/check runtime/template upgrade effort; if overhead grows, simplify the contract instead of adding layers.
- No auto-edit or auto-merge. `review`-mode docs and canonical sources require owner/architect review; high-risk changes require human approval.

## Language and modeling

Use DDD-lite. The current bounded context is `factory-operations` for the team workspace and factory lifecycle. Future product contexts are one per product when a real use case and domain owner exist. `docs/domain/glossary.yaml` is the canonical domain/ubiquitous language register; `docs/domain/ubiquitous-language.md` is generated. `docs/factory/language.yaml` remains the factory/team term register and is scoped differently. Do not impose one global product glossary across all products, and do not define product terms before a use case.

Run `make check-domain` to validate the register and generated file. Significant context/term/model changes need an ADR or register update.

## Capability mapping and profile autonomy

Use the capability steward for continuous mapping: capture demand/evidence, inventory profiles/skills/hooks/tools/processes, classify the gap, choose the minimal fix, and record a decision. The canonical registry is `docs/factory/capability-map.yaml`; `capability-map.md` is generated. Default autonomy is T0 propose-only. T1 permits bounded low-risk internal creation after a dry run; T2 and high-risk creation require explicit human approval. Reuse existing assets first; do not create a profile for a one-off task or style preference.

Run `make check-capability` to validate the registry, generated map, offline scan, and tests. The hook injects a mapping prompt for delegation/new-agent requests, records tool-gap candidates, and logs metadata only. No profile is created under T0.

## Roles and decision rights

| ID | Role | Responsibilities | Decision rights |
|---|---|---|---|
| default | personal assistant | Day-to-day task execution within the factory workspace | Execute assigned items; propose changes via PR |
| cos | chief of staff | Intake, planning, allocation, integration, quality review, coaching, reporting | Coordinate the agent roster; no production deploys |
| factory-owner | factory owner | Factory/product portfolio, priorities, acceptance, quality/security/ops risk | Approve root baseline changes; high-risk human approval |
| architect | system architect | Decomposes goals, designs workflows, contracts, evals, and architecture decisions | Design; does not deploy |
| swe | software engineer | Implements and tests changes in isolated worktrees; produces diffs, tests, handoff notes | Implement in worktrees; no production deploys |
| platform | platform engineer | CI/CD, infrastructure, observability, containers, IaC, release engineering | No production credentials or direct deploys |
| reviewer | quality engineer | Independent review; verifies work against acceptance criteria; runs checks, reviews diffs | Independent review; separate mode |
| product-designer | product designer | Designs user journeys, interaction states, accessible and responsive experiences, and prototypes | Design; hands traceable design decisions to engineering |
| requirements-engineer | requirements engineer | Elicits and refines requirements, drafts testable acceptance criteria, maintains traceability | Requirements spec and acceptance criteria; scope/acceptance with owner |
| quality-engineer | quality engineer | Owns cross-cutting test strategy, shared fixtures, acceptance and regression automation, test reliability | Test strategy and reliability; builders own tests with their changes |
| security-engineer | security engineer | Owns defensive threat modeling, security requirements and controls, alert triage, remediation evidence | Defensive controls; production/credentials/access rights changes require human approval |

No profile may authorize its own creation or privilege expansion. Profile creation follows the T0/T1/T2 policy and requires explicit human approval for T2 and high-risk creation.

## Metrics

Cycle time from spec to validated release; first-pass acceptance; rework/handoff defects; cost per verified outcome; change failure/rollback rate; security/privacy findings; factory/template upgrade effort; human touch rate by risk; capability gap count, reuse rate, profile creations, and cost per capability. Use these to improve the factory, not to optimize a single number.

### Metric baseline (item 08)

Baseline measured 2026-12-19 against `main`; all checks read-only, no new dashboard/service/infrastructure.

| Metric | Baseline value | Source / check | Cadence |
|---|---|---|---|
| Open code scanning alerts | 0 | `make security-audit` / `make check-security-alerts` | per PR + main push |
| AGENTS.md rule count | 22 rules across 3 AGENTS.md files | `make check-agents` | per change |
| Capability coverage | 9 covered / 1 gap / 2 future | `make check-capability` + `capability_map.py scan` | per capability change |
| Inventory items | 6 (all oss/free-to-use, cost free, status approved) | `make check-software-policy` | per inventory change |
| PR review threads unresolved | 0 | `make check-pr-comments PR=<n>` | per PR |
| Merged PRs (this plan) | items 01–07 merged (#62–#68) | PR history | per item |

### Architectural fitness checks

| Fitness check | Scope | Tool/Check | Pass threshold | Runs in CI |
|---|---|---|---|---|
| AGENTS.md rule validity | agent instructions | `make check-agents` | exit 0 | yes |
| Capability registry validity | capability map | `make check-capability` | exit 0 | yes |
| Security alert gate | repository scanning | `make check-security-alerts` | 0 open alerts | yes |
| Git workflow guardrails | branches/worktrees | `make git-check` | ok: true | yes |
| Software policy | inventory + ledger | `make check-software-policy` | OK | yes |
| Independent verification docs | acceptance assets | `make check-independent-verification` | exit 0 | yes |

Checks are mechanical (syntactic/semantic validators), not guarantees of design quality; independent review confirms they remain targeted and minimal. Baselines must precede targets; targets are set only when a real product use case exists.

## First pilot

The web use case is intentionally later. Maintain the factory skeleton and DDD-lite foundation until a real use case is chosen. Then choose one product archetype and one real use case. Create a product spec, select a template/version, define acceptance and risk gates, run the path end-to-end in a non-production environment, review, and document what the factory should change next. Do not build all archetypes at once.

## Acceptance record (final human acceptance)

Status: accepted by human principal. Final baseline commit: `7674ee9` (item 10 merge, plan removed). Plan authority: commit `695f2f6` (temporary plan, removed by item 10).

| Category | Status | Summary |
|----------|--------|---------|
| Execution items | Implemented | Items 01–10 complete (#62–#71), one PR per item, gitmoji commits, squash-merged |
| Independent review | Independently accepted | Items 01–02 manual verification; items 03–10 independent reviewer; item 10 reviewer + human principal |
| Automated checks | Operationally verified | check-agents, check-capability, check-security-alerts, security-audit, git-check, check-clean, check-merged-branches all OK; 0 open code scanning alerts; all PR threads resolved |
| Role architecture | Implemented | Seven roles in OPERATING-MODEL.md; T0 propose-only preserved; no profile self-authorization |
| Capability architecture | Implemented | capability-map.yaml valid; 9 covered / 1 gap / 2 future; zero MCP/skill/plugin installed |
| Runtime configuration | Operationally verified | `approvals.unattended_mode = deny` across all 7 profiles; hook doctor clean; no new profiles/credentials/paid services |
| Security & governance | Implemented & verified | TBR-001–TBR-004 risks in security-baseline.md; compensating controls + residual risk accepted; code scanning gate blocks open alerts |
| Supply-chain governance | Implemented | software-policy.md: no MCP/skill/plugin without recorded human approval; zero installed; paid exceptions per-named-agent only |
| Independent verification | Implemented | Goal gate template + frozen assets + dry-run evidence in independent-verification-example.md; implementer ≠ reviewer |
| Observability baseline | Implemented | Metric baseline + architectural fitness checks in OPERATING-MODEL.md; baselines precede targets |

### Accepted repository commit references
| Item | PR | Commit | Scope |
|------|-----|--------|-------|
| 01 | #62 | `1b28f04` | Runtime approval guardrail (`deny`) |
| 02 | #63 | `4d6c229` | Product-engineering accessibility/responsive checks |
| 03 | #64 | `347a818` | Role & decision-rights model documentation |
| 04 | #65 | `138933e` | Capability coverage & responsibility boundaries |
| 05 | #66 | `f1b0bc2` | Security trust-boundary risk record |
| 06 | #67 | `5559f71` | Skill/hook/MCP supply-chain integrity |
| 07 | #68 | `a0c531b` | Independent verification gate readiness |
| 08 | #69 | `dda204d` | Observability & architectural fitness baseline |
| 09 | #70 | `83b49fb` | Deferred/not-applicable (no product handoff) |
| 10 | #71 | `7674ee9` | Integrated assurance, cleanup, plan removal |

### Remaining limitations
- `docs/factory/independent-verification-example.md:36` references the deleted plan as a frozen asset (pre-existing doc text; doc-drift CI passed; non-blocking)
- product-engineering capability gap remains (no real product use case)
- production-deployment deferred (high-risk, blocked)
- Web use case intentionally later; no product archetype selected

### Accepted risks & exceptions
- Shared Git/GitHub, SSH/CLI cloud credentials, shared OS/user access, profile-as-principal assumption (TBR-001–TBR-004): compensating controls recorded; residual risk accepted by human review
- No unrecorded paid providers; ChatGPT not global default; pending setup in `docs/factory/todo-chatgpt-providers.md`

### Resource consumption
- Zero new infrastructure, paid services, or spending; all 6 inventory items OSS/free-to-use, cost free

### Lessons learned
- Role documentation must exist before claiming completion (item 03 corrected after independent review)
- PR numbers must be accurate in records (placeholders replaced with actual PR numbers)
- Independent review enforces ROOT-QALITY-001 (acceptance claims require evidence)

### Material design alternatives rejected
- No new profiles for one-off tasks (T0 propose-only preserved)
- No Penpot MCP (no real product needs visual design)
- No production deployment (no production access/credentials)
- No paid exceptions (ChatGPT not global default)
- No item 09 templates implemented prematurely (no product handoff exists)

### Historical assets
- Reused: existing roles, validators (`make check-*`), capability steward, independent reviewer role
- Adapted: item 03 completion record corrected per independent review
- Superseded: temporary execution plan (commit `695f2f6`) removed by item 10
- Rejected: PR #TBD placeholders replaced with actual PR numbers (#62–#71)

This acceptance record is the canonical record of the completed evolutionary architecture execution plan. No parallel documentation hierarchy was created.
