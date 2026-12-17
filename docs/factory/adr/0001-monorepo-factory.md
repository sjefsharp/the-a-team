# ADR-0001: Use a monorepo with independent product deployables for the software factory

- Status: accepted (direction approved)
- Date: 2026-12-16
- Scope: `sjefsharp/the-a-team`

## Context

The factory is intended to produce digital products broadly — websites, mobile apps, APIs/backend services, data/AI systems, integrations, and internal tools — depending on the use case. Products will share factory tooling, templates, security/testing practices, documentation, and release concerns, but their runtime/deployment needs will differ.

The question is whether to use one repository, multiple repositories, or a hybrid.

## Decision

Use a monorepo as the source workspace for first-party factory code, templates, product workspaces, schemas, docs, ADRs, and factory metadata. Treat products as independent deployables where their build/deploy/release needs differ, not as one universally deployed monolith.

In scope for this repository:

- Factory orchestrator, templates/capability packs, platform/CI, schemas, tools.
- Product workspaces under `products/<slug>/` with specs, app/workspace code, tests, deploy, and product docs.
- Shared packages for genuinely shared design/SDK/utility code.
- Factory/product documentation and language registers.

Out of scope for this repository:

- Build artifacts, secrets, production data, and third-party assets; these have separate storage/access/lifecycle rules.
- A claim that every product must use the same architecture, release cadence, or deployment target.

The factory will start with one or two product archetypes (likely web and/or API/backend) and one real use case. It will support additional archetypes through templates/capability packs rather than a universal app generator.

Products are configured/generated from a product spec plus a template/version. Templates and shared packages are versioned; products may diverge and should have upgrade paths. Release streams can differ by factory core, template, shared package, and product.

## Alternatives considered

- **Polyrepo per product:** cleaner independent releases, but more duplicated factory/tooling/contract work and harder cross-cutting changes.
- **Single monolith for everything:** simpler initially, but likely forces unrelated products/deployables into one release/ops model and blurs ownership.
- **Universal app generator:** attractive for breadth, but risks over-abstracting platform/use-case differences and producing unverified code.

Decision: monorepo for source/factory coherence, with explicit product/deployable boundaries and independent release where needed.

## Consequences

Benefits: shared tooling/contracts/tests/docs, atomic cross-cutting changes, easier template/security gate updates, one place for factory/product metadata.

Costs/risks: larger repository/CI blast radius; need workspace/affected-build discipline, path-based CI, CODEOWNERS, independent pipelines, and careful secret/artifact boundaries. Template upgrades must be managed; products can diverge. Monorepo does not mean one deployment or one release.

## Non-goals

- Not a universal app generator.
- Not one deployable/release for every product.
- Not committing build artifacts/secrets/production data.
- Not importing the old repository’s register as canonical.

## Review/reversal

Revisit if repository/CI complexity or product isolation needs outweigh the benefits, or if a product has a distinct compliance/ownership/deployment boundary that warrants a separate repository. Any such split should be an ADR with migration/ownership consequences.