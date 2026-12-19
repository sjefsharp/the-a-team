# Agent Evaluation Report — Sample

Status: illustrative sample for item 15; replace with real results per execution-plan item
Commit: HEAD of the item PR
Evaluator: independent validation subagent / reviewer
Date: when the item PR is validated

## Checks run

- `make check-agent-evaluation`: validator + unit tests for `scripts/agent_evaluation_docs.py` (target: pass)
- `make check-capability`: `capability_map validate` and `capability_map scan --offline --format md` (target: pass, fresh generated map)
- `make doc-drift`: read-only documentation-drift report (target: candidates dispositioned, no auto-edit)
- `make check-agents`: AGENTS.md hierarchy, rules, map entries (target: pass)

## Results

- Validator: example passes; unit tests pass.
- Capability scan: covers existing profiles/skills/hooks; `agent-evaluation` is covered as a reuse skeleton; remaining justified gaps are web-pilot (future), product-engineering (gap, Penpot MCP only if a real product needs it), and production-deployment (blocked-high-risk, approval-gated).
- Doc drift: no unmanaged high-confidence candidates in this sample; any candidate is a review prompt, not an edit.
- AGENTS.md: within budget; no root growth without replacement/budget approval.

## Drift and conflict findings

- Drift candidates: none in this sample.
- Conflicts: none; no duplicate capability IDs or profile/skill/hook names; no duplicate docs-manifest triggers/sources.
- Residual risk: evaluation skeleton demonstrates configuration, not demonstrated effectiveness; effectiveness will be validated in item 17 pilot.

## Evidence IDs

RUN-003: agent evaluation report sample.
TEST-###: per-item validator unit tests.

## Review gate

Independent subagent validation in a fresh context before checkoff; all CI checks green; zero unresolved PR threads; human review for evaluation scope or runtime changes.