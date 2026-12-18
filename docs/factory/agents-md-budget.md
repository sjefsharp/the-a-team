# AGENTS.md root budget

Root `AGENTS.md` has a hard 100-line cap. The budget workflow detects pressure, proposes a scoped move or condense, validates the proposal, and leaves the final root-baseline decision to human review.

## Tools

- `make budget` reports root lines, cap, headroom, rule count, and pressure. It does not edit files.
- `python3 scripts/agents_budget.py --repo . --json` returns the same data as JSON for scripts or hooks.
- `make check-root-proposal PROPOSED=<path-to-AGENTS.md>` checks a proposed root for the 100-line cap, missing/extra rule IDs, dropped rule labels, and required frontmatter keys.
- `make test-agents-budget` runs the budget and proposal tests plus the hook test.

## Workflow

1. Run `make budget`. If headroom is at least one line, `make new-context` can proceed normally.
2. At cap or with no headroom, use `skills/agents-md-budget` to separate non-rule content from rules. Prefer moving explanations, examples, commands, or duplicates to a child card or doc.
3. Do not delete a rule to hit the cap. If a rule must change, preserve its ID and `Action`, `Verification`, and `Enforcement` meaning; flag any change to a MUST, MUST NOT, or approval condition.
4. Save the proposed root and a short ledger: what moved or condensed, destination, reason, and validation result.
5. Run `make check-root-proposal PROPOSED=<path>` before applying. Use a path inside the repository, such as `.agents/AGENTS.proposed.md`. Apply in a worktree, run `make check-agents`, and run the relevant context/tests.
6. Request human review for the root baseline. Do not auto-apply or auto-merge.

## Hook

`hooks/agents_md_budget.py` is a Hermes shell hook. It blocks `make new-context` when the current working directory's `AGENTS.md` is at 100 lines and reminds the agent when the root is at 99 lines.

Add these entries to the `hooks:` section in `~/.hermes/config.yaml`:

```yaml
pre_tool_call:
  - command: "python3 /home/sjefsharp/Projects/the-a-team/hooks/agents_md_budget.py"
    timeout: 10
pre_llm_call:
  - command: "python3 /home/sjefsharp/Projects/the-a-team/hooks/agents_md_budget.py"
    timeout: 10
```

The hook uses the payload's `cwd`, so it targets the repository you are working in. Test the hook with `hermes hooks test pre_tool_call` and `hermes hooks doctor`. Hermes may require first-use consent or an allowlist entry; do not bypass that gate.

## Decision rule

If no safe proposal fits within the cap, stop and report the blocker. Do not use blank-line removal, delete a rule, or merge an unapproved root change to clear the cap.