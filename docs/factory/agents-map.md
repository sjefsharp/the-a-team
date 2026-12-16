# AGENTS.md map

This manifest is the source of truth for which AGENTS.md files exist and what they govern. The validator checks that every mapped file exists and that every AGENTS.md in the repository is mapped.

| Path | Scope | Why | Owner | Status |
|---|---|---|---|---|
| /AGENTS.md | repository | Factory-wide baseline, escalation, change control | factory-owner | active |
| /factory/AGENTS.md | factory/** | Factory core, templates, security, release rules | factory-owner | active |
| /products/AGENTS.md | products/** | Product workspace, brief/risk/language rules | factory-owner | active |