# Research gate trial

Date: 2026-12-18  
Scope: six-case research-gate trial plus one Context7 MCP check on PyYAML, a library the repo already uses.  
Branch: `fix/research-gate-trial`  
User action required: none.

## Method

- I exercised the hook through stdin with a synthetic `pre_llm_call` payload. It injects the research contract only on the first turn of a matching message and deduplicates by turn ID.
- The six cases cover three expected-research and three expected-no-research situations.
- I probed Context7 directly against `https://mcp.context7.com/mcp` with JSON-RPC: initialize, `tools/list`, `resolve-library-id`, then `query-docs`. I did not install it in Hermes or use an API key.

## Results

| Case | Expected research | Hook fired | Observed handling | Evidence |
| --- | --- | --- | --- | --- |
| Local helper refactor | No | No | Inspect the local code and tests; no web search. | Repository source of truth |
| Explain TTL | No | No | Stable definition; no citation unless a dated example is load-bearing. | Domain knowledge |
| Current PyYAML `safe_load` API | Yes | Yes | Use library docs; describe `safe_load` as parsing the first document with only basic YAML tags, equivalent to `load(stream, SafeLoader)`, and rejecting unsafe Python tags with `ConstructorError`. | Context7 `/yaml/pyyaml` and PyYAML repo |
| Latest Hermes version | Yes | Yes | Stable release v1.0.7 (2026-12-17); a newer canary exists. | GitHub releases |
| Context7 free-tier limits | Yes | Yes | Free: 1,000 API calls/month and every public library; private repos, team features, and extra calls are paid. OAuth setup can avoid an API key. | Context7 plans/pricing |
| Changelog entry for the budget guard PR | No | No | Draft from the local diff and intent; no external fact. | Local PR/diff |

The hook matched the expected need in all six cases: 3 research-gated, 3 not gated, 0 false positives after removing the broad `changelog` keyword. The remaining keyword heuristic is not semantic: it can still fire on local code that mentions “API” or “version,” and it will miss a question that needs research without a trigger word. The skill, not the hook, is the authority.

## Context7 check

Probe result:

- Server: Context7 4.9.15
- Tools: `resolve-library-id`, `query-docs`
- Library: PyYAML
- Library ID: `/yaml/pyyaml`
- Docs response: about 5,150 characters of API/source content
- Authentication: no API key used; free endpoint worked

The probe used this command:

```bash
python3 scripts/context7_probe.py --library PyYAML --question "How does safe_load work?"
```

## Context7 behavior

Context7’s own instructions are narrow. Call it before writing code, config, or commands that use a library, or before stating library API, options, defaults, limits, versions, or features. Skip it for concepts, pasted docs, reviews/edits that need no new library API, standard shell/git commands, and docs already fetched in the conversation. That supports using it as a library-doc retrieval tool, not a general research hook.

Context7’s public docs describe the free tier as 1,000 API calls per month and every public library. Private repositories, team features, and extra calls are paid. Public docs refresh by popularity, and private libraries are not refreshed automatically, so Context7 is not a freshness guarantee by itself.

## Trial verdict

The trial supports a narrow, triggered research gate rather than always-research. Keep the skill and decision table as the authority. Keep the hook only as a keyword reminder. Use Context7 for library/framework/API questions only. Keep a separate repo freshness pipeline. Do not make always-research a global default.

Activation status: enabled on 2026-12-18. The hook is in the global `pre_llm_call` config with a 10-second timeout, allowlisted, and passes `hermes hooks doctor`. A synthetic “current PyYAML safe_load API” payload produced the `RESEARCH GATE` context; a triggerless local task produced no injection. It remains a keyword reminder, not a semantic router.

## Next step

Watch the next normal-use sessions for false positives on local “API”/“version” wording and false negatives on research questions without trigger words. If misses matter, add an explicit `research` opt-in or a semantic router before broadening the keyword list.