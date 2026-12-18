# Agent context index

This index is the entry point for bounded-context cards. It is not a second rulebook: root `/AGENTS.md` and the nearest child `AGENTS.md` remain authoritative for rules. Cards link to canonical sources; they do not replace them.

## Current contexts

| Context | Agent card | Use when |
|---|---|---|
| `factory-operations` | [`contexts/factory-operations.md`](contexts/factory-operations.md) | Any factory workspace, template, quality-gate, workflow, or factory-operations task |
| future product | [`contexts/_template.md`](contexts/_template.md) | Only after a product context is approved; do not create one now |

## Card rules

- One card per bounded context. Use the template for future contexts; run `make new-context` or `scripts/new_agent_context.py` to scaffold and reconcile indexes.
- Keep cards to **150 lines**; put procedures in skills/runbooks and details in the canonical docs.
- Link to `docs/domain/context-map.md` and `docs/domain/glossary.yaml` instead of repeating terms or boundaries.
- State scope, owned boundaries, read-first sources, a few invariants/silent failures, and cross-boundary behavior.
- Use `make new-context` when adding a context. Do not hand-edit the card, `docs/agents/README.md`, root `AGENTS.md` table, `docs/domain/context-map.md`, or `docs/factory/docs-manifest.json` separately.
- Before merge, run `make check-pr-comments PR=NUMBER`; resolve or reply to every review thread, including Codex findings. Do not merge with unresolved threads; a decline needs a rationale.
- No orphan cards: every card must appear in this index and the root context table.

## Maintenance

Review cards when a context changes. Prune stale links and obsolete invariants. Do not use this index as a wiki or RAG source of truth; the repository is canonical.