# Agent context index

This index is the entry point for bounded-context cards. It is not a second rulebook: root `/AGENTS.md` and the nearest child `AGENTS.md` remain authoritative for rules. Cards link to canonical sources; they do not replace them.

## Current contexts

| Context | Agent card | Use when |
|---|---|---|
| `factory-operations` | [`contexts/factory-operations.md`](contexts/factory-operations.md) | Any factory workspace, template, quality-gate, workflow, or factory-operations task |
| future product | [`contexts/_template.md`](contexts/_template.md) | Only after a product context is approved; do not create one now |

## Card rules

- One card per bounded context. Use the template for future contexts.
- Keep cards to **150 lines**; put procedures in skills/runbooks and details in the canonical docs.
- Link to `docs/domain/context-map.md` and `docs/domain/glossary.yaml` instead of repeating terms or boundaries.
- State scope, owned boundaries, read-first sources, a few invariants/silent failures, and cross-boundary behavior.
- Update `docs/domain/context-map.md`, the root context table, and `docs/factory/agents-map.md` in the same change set when a context is added or removed.
- No orphan cards: every card must appear in this index and the root context table.

## Maintenance

Review cards when a context changes. Prune stale links and obsolete invariants. Do not use this index as a wiki or RAG source of truth; the repository is canonical.