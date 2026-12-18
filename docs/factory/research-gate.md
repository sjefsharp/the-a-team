---
owners: [factory-owner]
review: 2026-12-25
---

# Research gate

Use a research gate when an answer depends on current, version-specific, external, or contested facts. Do not make web research the default for every prompt.

## Decision rule

Research when a claim is load-bearing and could be wrong without it: current versions, APIs, defaults, limits, pricing, security advisories, compatibility, or contested facts.

Do not research when the repository, local diff, stable concept, or user-provided source is the source of truth. A local refactor, a stable definition, and a changelog entry from an existing PR usually do not need retrieval.

## Output contract

Use this short block before or with the answer:

```text
Research: needed | not needed
Why: <one sentence>
Sources: <n> or none
Confidence: high | medium | low
```

When research is needed, cite the sources behind load-bearing claims and give a “current as of” date. When it is not needed, do not add citations for appearance. State uncertainty when the evidence is thin.

## Source hierarchy

1. Official documentation and release notes.
2. Vendor primary sources.
3. Reputable secondary sources.
4. Forums, snippets, and search-result summaries, only as leads.

Context7 is for library/framework/API documentation. It is not a general web-search replacement, and it does not maintain repository documentation. If it is unavailable, answer without it and say what was not checked.

## Implementation

- `skills/research-gate/SKILL.md` carries the decision table and trial cases.
- `hooks/research_gate_hook.py` injects the contract on narrow trigger keywords. It is a heuristic, not a semantic classifier; the skill is the authority.
- `scripts/research_eval.py` holds the six trial cases.
- `scripts/context7_probe.py` tests Context7’s MCP endpoint without installing it in Hermes.

The trial lives in `research-gate-trial.md`. Activate the hook only after the trial result is reviewed; the hook is tested by stdin, not globally enabled.