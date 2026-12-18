# factory-operations — agent context

Status: active. Owner: factory-owner.
Scope: `factory/**` and the team workspace/factory lifecycle.

## Owns / publishes

Owns the team workspace and factory lifecycle: intake, discovery/design, scaffold/generate, build/test/validate, release/operate, and factory improvement. Publishes templates, briefs/specs, acceptance/risk contracts, and build/release interfaces. Future product contexts consume them and report feedback.

## Read first

- `docs/domain/context-map.md` for boundaries and relationships.
- `docs/domain/glossary.yaml` for canonical factory terms.
- `docs/factory/agents-map.md` for `AGENTS.md` scope.
- `docs/factory/README.md` for the factory documentation index.
- `docs/factory/security-baseline.md` and `docs/factory/software-policy.md` for security/provider gates.

## Invariants / silent failures

- A child rule may specialize, not weaken, root security, legal, quality, or change-control rules.
- Do not create a product context or product terms before a real use case and owner.
- Do not share a database, domain model, or internal schema between product contexts by default.
- Template changes need a version/manifest update and a fixture; generated output needs an upgrade note.

## Local gates

- `make check-agents` for instruction hierarchy and rules.
- `make check-capability` for capability/profile changes.
- `make check-software-policy` for paid/provider changes.
- `make check-security-alerts` for code scanning.
- `make git-check` / `make git-check-pr` for workflow and PR guardrails.

## Cross-boundary

If a change needs another context, stop and name the boundary, the published interface, and the approval/review path. Do not merge across contexts by default.