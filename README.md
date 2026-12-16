# the-a-team

Source workspace for a software factory that turns a product/use-case specification into a maintained digital product. Products are independent deployables, not one monolith.

## Status

Skeleton: factory operating documentation is in place under `docs/factory/`; no product code yet. ADR-0001 (monorepo with independent product deployables) is accepted, and the charter/ownership package was approved by the human principal on 2026-12-16. Pilot intake is blocked pending a real use case.

## Agent governance

Root/child `AGENTS.md` files define agent behavior; `docs/factory/agents-map.md` maps them; `scripts/check_agents_md.py` validates hierarchy/format. Run `make check-agents` locally and rely on the required CI check for authoritative enforcement.

## Read in order

1. `docs/factory/CHARTER.md`
2. `docs/factory/OWNERSHIP.md`
3. `docs/factory/OPERATING-MODEL.md`
4. `docs/factory/adr/0001-monorepo-factory.md`
5. `docs/factory/language.yaml`
6. `docs/products/README.md`

## Current focus

Select one product archetype and one real use case, write the product brief with acceptance criteria and risk gates, then run one pilot end-to-end in a non-production environment. Expand only after the factory proves the path.

## Working rules

- Specification before code.
- Versioned templates; pin the template/version in the product spec.
- No build artifacts, secrets, or production data in the repository.
- Independent review before acceptance; high-risk/irreversible actions need human approval.
- Every edit through a worktree/PR with required review; no direct pushes to `main`.