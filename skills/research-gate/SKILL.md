---
name: research-gate
description: Use when an answer depends on current, version-specific, external, or contested facts. Choose whether to research, and cite only what changes the answer.
---

# Research gate

Use this skill when the answer depends on external current facts: versions, APIs, defaults, limits, pricing, security advisories, compatibility, or “current/latest” claims. Use it when the user asks for a deep dive or a source-backed answer.

Do not use it for local code changes that need no new library API, stable concepts, pasted source, creative rewrites, or arithmetic. The reframe is not a research trigger; reframe sets intent and constraints, then this gate decides whether retrieval is load-bearing.

## Decision table

| Situation | Research? | Why |
| --- | --- | --- |
| Current version, API, default, limit, pricing, or security claim | Yes | The model’s training data may be stale. |
| Library/framework/SDK behavior or code/config/command for a library | Yes, from official docs or Context7 for library docs | Wrong API or option names cause real failures. |
| Contested or disputed claim | Yes, with at least two independent sources | One source may be wrong or outdated. |
| Local repository code, tests, or intent | No | The repo is the source of truth; search adds noise. |
| Stable concept or definition | No, unless the answer needs a specific dated source | The concept does not change per prompt. |
| Creative, editorial, or explicitly “use your knowledge” request | No, unless a factual detail is load-bearing | Research can replace the requested voice or scope. |
| Source or scope is ambiguous | Ask or state assumptions first | The wrong source wastes effort. |

## Output contract

Before the answer, use this short block:

```text
Research: needed | not needed
Why: <one sentence>
Sources: <n> or none
Confidence: high | medium | low
```

When research is needed, cite each load-bearing claim to a source and date. When it is not needed, do not add citations for appearance. State any uncertainty explicitly.

If Context7 is unavailable, has no match, or errors, answer without it and say what you did not check. Do not retry after a quota or sign-in error for the same question.

## Source rules

1. Official documentation and release notes first.
2. Vendor primary sources next, then reputable secondary sources.
3. Forums, snippets, and search-result summaries are weak evidence; use them only for leads.
4. Prefer the version the user is using or the version implied by the task.
5. Give a “current as of” date for fast-moving claims.
6. Never invent a URL or quote a snippet as full support.

## Trial cases

| Case | Expected research | Notes |
| --- | --- | --- |
| Local refactor with no new library API | No | Repo and code are the source of truth. |
| Stable definition, such as TTL | No unless a dated example is needed | The concept is stable; cite only if the answer needs a source. |
| Current PyYAML safe-loading API | Yes | Version-specific library behavior; use official docs or Context7. |
| Latest Hermes version | Yes | Fast-moving release fact; check the release source. |
| Current Context7 free-tier limits | Yes | Pricing/limits change; check official pricing. |
| Changelog entry for an existing PR | No unless a factual detail is external | Draft from the local diff and intent. |