# <context> — agent context

Status: proposed. Owner: <owner>.
Scope: `<path/glob>` — the code/domain this context owns.

## Owns / publishes

- Owns: `<core responsibilities>`.
- Publishes: `<contracts/interfaces/artifacts>`.
- Consumes: `<external contracts/artifacts>`.

## Read first

- `docs/domain/context-map.md` for boundaries and relationships.
- `docs/domain/glossary.yaml` for canonical terms.
- `<relevant spec/ADR/runbook>` for the nearest decision.

## Invariants / silent failures

- `<invariant the agent must not violate>`.
- `<silent failure or expensive mistake>`.
- `<cross-boundary rule>`.

## Local gates

- `<narrow test/check>` for ordinary changes.
- `<risk gate/approval>` for high-risk changes.

## Cross-boundary

If a change needs another context, stop and name the boundary, the published interface, and the approval/review path. Do not merge across contexts by default.