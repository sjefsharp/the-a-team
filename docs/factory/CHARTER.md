# Factory Charter

## Mission

Build a repeatable software factory that turns a product/use-case specification into a maintained digital product. The factory may produce websites, mobile apps, APIs/backend services, data/AI systems, integrations, and internal tools, depending on the use case.

The factory is a system, not a single prompt: intake, discovery/design, scaffolding/generation, build/test, release, operations/learning, and factory improvement. The repository is a workspace for this team and for future products, not a product repository yet.

## Principles

- **Specification before code.** A product brief, scope, non-goals, constraints, and acceptance criteria come before implementation.
- **Templates and versions.** Use versioned product archetypes/templates and capability packs; don’t invent a universal generator for every product.
- **Reproducible products.** A product should be generated/configured from a spec plus a template version, with a clear upgrade path.
- **Independent deployables.** The monorepo can host many products, but they should have independent build/deploy/release boundaries where needed.
- **Quality gates by risk.** Automated tests, security/privacy, accessibility/performance as relevant, migration/rollback, and human checkpoints for high-risk actions.
- **Human authority.** The human principal has final authority over business/legal/ethical commitments, budget, data access, high-risk/irreversible actions, and external communication.
- **Accountable agent ownership.** A factory-owner agent owns the factory/portfolio direction within a written charter; it does not self-implement or self-certify.
- **Canonical content.** Docs, ADRs, schemas, and language are edited through reviewed changes; no silent canonical rewrites.
- **No overreach.** Start with one archetype/use case; expand after the factory proves itself.
- **Workspace first, product later.** The team workspace and factory operations are the current domain. Product contexts and product terms wait for a real use case and domain owner.
- **DDD-lite.** Use strategic boundaries and only the tactical patterns a real workflow needs. Do not force a full model before discovery.
- **Reuse before create.** Map demand to existing profiles, skills, hooks, tools, and processes before adding a profile. Create only when a capability gap is real and a profile is the minimal fix.

## Factory lifecycle

1. **Intake/product spec** — problem, users, outcome, scope, non-goals, platform, data, compliance, success metrics.
2. **Discovery/design** — archetype/template selection, architecture, UX, data, security/ops, cost/risk.
3. **Scaffold/generate** — create the product workspace from the spec + template version; separate generated code from factory core.
4. **Build/test/validate** — automated checks, contract/security/accessibility/performance as relevant, review.
5. **Deploy/release** — environments, migrations, rollout, rollback; human approval by risk.
6. **Operate/learn** — monitoring, feedback, incidents, product iteration.
7. **Improve factory** — update templates, gates, docs, language, and automation based on evidence.

## Roles

See `OWNERSHIP.md`. Short version: human principal has final authority; factory-owner agent owns factory/portfolio direction within the charter; CoS coordinates delivery; architect owns design/contracts/ADR; SWE/platform build; reviewer independently verifies.

## Non-goals

- A single universal app generator.
- Building every platform at once.
- A separate wiki/RAG as the source of truth.
- Defining product terms or a full model before a real use case.
- Creating profiles for one-off tasks, style preferences, or every new request.
- Autonomous deploy/publish/spend/delete/external communication/production-data access.
- Treating generated code as verified without specs/tests/review.

## Success

The factory is useful when it is repeatable, observable, safe, cost-aware, and faster than doing everything manually — while producing products that meet their specs and survive operation.