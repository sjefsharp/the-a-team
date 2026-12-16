# Product Workspaces

A product workspace is the per-product home inside the monorepo. It is not the factory template and not the whole repository.

## Recommended structure

```text
products/<slug>/
  README.md              # what it is, users, outcome, status, owner
  spec/                  # product brief, requirements, acceptance, constraints, non-goals
  app/ or workspace/     # the product's code/workspace
  tests/                 # product/contract/integration tests
  deploy/                # environments, rollout/rollback, runbooks (as appropriate)
  docs/                  # product decisions, language register, operational notes
  product.yaml           # slug, archetype, template/version, owner, status (if used)
```

Use the product’s own language register if it has a domain; do not force factory terms into the product domain. Keep factory-level terms in `docs/factory/language.yaml`.

## Product brief minimum

- Problem/opportunity and users.
- Outcome/success metrics.
- In scope / out of scope.
- Platform/archetype and template/version.
- Data, privacy/security/compliance constraints.
- Integrations/dependencies.
- Cost/ops/rollout/rollback considerations.
- Acceptance criteria and quality gates.
- Human checkpoints/risk level.

## Lifecycle

1. Human/product sponsor and factory-owner define/approve the brief.
2. Architect recommends design/template/version.
3. SWE/platform scaffold/build/test within the assigned workspace.
4. Reviewer independently verifies against acceptance/risk gates.
5. Release/rollout with risk-appropriate approval and rollback plan.
6. Operate, learn, and update the product/factory.

## Rules

- Generated code is a hypothesis; specs/tests/review are the truth.
- No build artifacts, secrets, or production data committed to the repo.
- Significant changes need ADRs; domain/term changes update the relevant register in the same change set.
- The factory owner owns the factory/portfolio; the product owner owns the product’s scope/acceptance within that.