---
description: Use when AGENTS.md is near or at the 100-line cap and a context or row must be added. Produces a scoped move or condense proposal and validates it before applying.
name: agents-md-budget
---

# Agents MD budget

## Use when

- `make budget` reports no headroom for a context row.
- The root is at 99-100 lines and a change needs one more line.
- A proposed root diff must be checked before applying it.

## Inputs

- `AGENTS.md` and its rule IDs.
- Child `AGENTS.md` files, context cards, and canonical docs that can own the moved detail.
- The requested change and its acceptance criteria.

## Workflow

1. Run `make budget` or `python3 scripts/agents_budget.py --repo . --json`. Record line count, headroom, rule IDs, and pressure.
2. Separate non-rule content from rules. Prefer moving explanations, examples, commands, or duplicates to a child card or doc. Do not move a global rule out of the root unless the root delegation is intentional and reviewed.
3. If rules must be condensed, preserve each rule ID and its `Action`, `Verification`, and `Enforcement` meaning. Flag any wording that changes a MUST, MUST NOT, or approval condition.
4. Write a proposed `AGENTS.md` and a short ledger: what moved or condensed, destination, reason, and validation result.
5. Run `make check-root-proposal PROPOSED=<path>`. It must pass before the proposal is applied.
6. Apply the proposal in a worktree, run `make check-agents`, and run the relevant context/tests. Root baseline changes still need human review.
7. If no safe proposal fits, stop and report that the change cannot be added without a scope or policy decision.

## Hard rules

- Never delete a root rule to hit the cap.
- Never auto-apply a root proposal or auto-merge it.
- Do not use blank-line removal as fake compression.
- Do not bypass the 100-line cap.
- Do not claim validation without running it.

## Output

Return a concise decision: budget status, proposal summary, ledger, validator result, remaining risk, and the next action. If rejected, list the exact blocker.