# AGENTS.md authoring and review guide

This guide applies to root and child `AGENTS.md` files. `AGENTS.md` is a concise behavioral contract and onboarding context, not a full manual. Detailed procedures belong in skills/runbooks/docs; link to them.

## Scope and precedence

- Root `/AGENTS.md` is the factory-wide baseline.
- Child `AGENTS.md` files apply to their subtree. They add/specialize; they must not weaken root security, legal, quality, or change-control rules.
- If a child appears to conflict with root, it must cite the root rule and state the permitted exception/justification. Otherwise root wins and the change is rejected.
- `docs/factory/agents-map.md` is the manifest. Add/update it when adding/removing an `AGENTS.md`.
- Use progressive disclosure: root has universal rules and links; child files have local rules; skills/runbooks have procedures.

## ISO/IEC/IEEE 29148:2018 lens

Use 5.2.5–5.2.7 as a quality/validation checklist for normative rules. Do not turn explanatory prose into requirements.

### Individual rules (5.2.5)

- **Necessary:** Why does this rule exist? Link to a risk, ADR, policy, or accepted practice.
- **Appropriate:** Is the level of detail right for this context? Avoid design-specific “how” in `AGENTS.md`.
- **Unambiguous:** Define trigger, scope, terms, exceptions, and failure behavior. Avoid vague/general terms.
- **Complete:** Cover normal cases, exceptions, and what to do when blocked/uncertain.
- **Singular:** One obligation per rule. Split compound rules.
- **Feasible:** The agent has the tools/permissions/resources. If not, require a blocker/request or downgrade the obligation.
- **Verifiable:** Provide a verification method and enforcement level. If no check exists, do not use `MUST`; label advisory/`SHOULD` with justification.
- **Correct:** The rule matches current intent and does not contradict other rules.
- **Conforming:** Follow the file/rule format, ID scheme, and normative-keyword convention.

### Rule set (5.2.6)

- **Complete:** All applicable files/boundaries/exceptions are represented.
- **Consistent:** No duplicates/contradictions; use rule IDs and the manifest; review semantic conflicts.
- **Feasible:** The set as a whole is executable within agent limits.
- **Comprehensible:** Clear language, structure, and progressive disclosure.
- **Able to be validated:** Each material rule has a check/eval/review path.

### Language (5.2.7)

- State **what** is needed, not **how** to implement it. Put tool procedures in skills/runbooks.
- Avoid vague/general terms (“appropriately,” “reasonable,” “as needed”) unless defined.
- Use RFC 2119/8174 keywords only in normative rules: `MUST`/`MUST NOT`, `SHOULD`/`SHOULD NOT`, `MAY`. Define them once in root. Do not use `MUST` for preferences.

## Rule template

Stable rule:

```md
### RULE-ID — Short title
- **Action:** The agent MUST/SHOULD/MAY <one observable obligation>.
- **Verification:** <check/test/review/approval record>.
- **Enforcement:** deterministic | human review | advisory.
```

Conditional/high-impact rule:

```md
### RULE-ID — Short title
- **Trigger:** When <observable condition/scope>.
- **Action:** The agent MUST <one obligation>. MUST NOT <prohibition>.
- **Expected outcome:** <observable result>.
- **Verification:** <check/test/review/approval record>.
- **Enforcement:** deterministic | human review | advisory.
```

Rule IDs: `ROOT-###-###`, `FACTORY-###-###`, `PROD-###-###`, etc. Stable; do not reuse IDs. Add a new ID rather than silently changing an obligation’s meaning.

## Verification and enforcement

| Enforcement | Use for | Limit |
|---|---|---|
| Deterministic | File/format/link/presence checks, known command/tool patterns | Cannot judge intent or all agent reasoning |
| CI/pre-commit/push | Repo-wide checks and required gates | Can be bypassed locally; CI is authoritative |
| Human review | Semantics, risk, legal/ethical, root baseline | Scalability/throughput limits |
| Advisory/evals | Judgment-heavy instructions | Not a guarantee; measure and improve |

Every `MUST`/`SHOULD` should have a verification method and an enforcement level. If neither exists, the text is guidance, not a requirement.

## Authoring process

1. Identify the scope and the least specific file that needs the rule.
2. Use the `agents-md-steward` skill for authoring/audit.
3. Write one obligation; add Trigger/Expected outcome only when conditional/high-impact.
4. Add verification/enforcement; link rationale/ADR/policy where useful.
5. Add/update `docs/factory/agents-map.md` if adding/removing a file.
6. Run `python3 scripts/check_agents_md.py`.
7. Run instruction evals/review for semantics; do not rely on format checks alone.
8. Merge via worktree/PR; root baseline changes need factory-owner/architect review; high-risk baseline changes need human approval.

## Progressive disclosure

- Root `/AGENTS.md` is a **100-line** index: scope, commands, context table, read-next links, and non-negotiable rules.
- Child `AGENTS.md` files are local overlays, max **80 lines**; link to the root/context cards rather than duplicating rules.
- Bounded-context cards under `docs/agents/contexts/` are max **150 lines**. Link to `docs/domain/context-map.md` and `docs/domain/glossary.yaml`; do not duplicate terms or boundaries.
- Use plain links and “read when” triggers. Avoid `@imports` in `AGENTS.md` because they load with the parent and defeat progressive disclosure.
- The root context table, `docs/agents/README.md`, and `docs/domain/context-map.md` must reconcile. Every current context needs a card; every card must be indexed and rooted.

## Creating a context

Use one command; do not hand-edit the scaffold:

```sh
make new-context \
  NAME=<kebab-case> \
  SCOPE='<path/glob>' \
  OWNS='<core responsibilities>' \
  PUBLISHES='<contracts/interfaces/artifacts>' \
  CONSUMES='<external contracts/artifacts>'
```

The script creates the card from the template, adds index/root/context-map entries, adds the docs-manifest entry, and runs `make check-agents`. Keep the context-map semantics for review; mechanical reconciliation must not be manual.

### Root budget pressure

Root `/AGENTS.md` is capped at 100 lines. When the cap or near-cap pressure blocks a context row, run `make budget`, use `skills/agents-md-budget` to propose a move or condense, and validate the proposal with `make check-root-proposal PROPOSED=<path>`. A safe proposal must preserve every rule ID and its `Action`, `Verification`, and `Enforcement` meaning. Apply it in a worktree, run `make check-agents`, and send the root baseline for human review. Do not delete a rule, remove blank lines to fake compression, or auto-merge a root change. See `docs/factory/agents-md-budget.md` for the hook setup.

## Hermes loading

Hermes loads `AGENTS.md` from cwd only; it does not inherit root/child files automatically. Run `make repo-context` from the directory whose hierarchy you need; it discovers the repo root from cwd and prints root plus every applicable child. Do not duplicate rules across a loader output.

If Hermes must receive the hierarchy automatically, add a Hermes-specific loader/skill or an explicit `.hermes.md` contract. Remember `.hermes.md` wins discovery over `AGENTS.md` and walks to the git root; keep it thin and linked. Test the loader for root-only, nested child, sibling exclusion, and outside-repo failure.

See `docs/factory/profile-hooks.md` for the profile hook inheritance design.

`make check-agents` includes `test-repo-context` so the loader behavior stays verified.

## Repository wiring

Local:

```sh
make check-agents
make install-agents-hooks
```

`make install-agents-hooks` sets `core.hooksPath .githooks`; the pre-commit hook runs the checker. CI (`.github/workflows/agents-md-check.yml`) runs the same check on pull requests and pushes to `main`. CI is authoritative; hooks are fast feedback and can be bypassed.

The validator checks manifest/file presence, unique rule IDs, required fields, RFC 2119 keywords in Action, Trigger/Expected outcome pairing, placeholder text, line limits, and links. It does not judge semantic compliance; use review/evals for that.

## Review checklist

- Is the rule necessary and appropriately scoped?
- Is it singular/atomic and unambiguous?
- Is it feasible with the agent’s tools/permissions?
- Does it have verification/enforcement?
- Does it duplicate another rule? If so, link instead.
- Does it conflict with root/another file? If so, resolve or cite an exception.
- Does it state what is needed rather than tool-specific how?
- Is the language precise, with no vague/undefined terms?
- Is the map current and the file validated?
- Is the rule tested/evaluated, or only asserted?

## Anti-patterns

- Every sentence is `MUST`; keywords lose meaning.
- Duplicating root rules in every child.
- Putting full tool procedures in `AGENTS.md`.
- A hook/CI check treated as semantic judgment.
- A rule with no verification or enforcement.
- `AGENTS.md` sprawl without a map.
- Relying on `AGENTS.md` alone for security-critical controls; enforce in tool permissions/CI where possible.