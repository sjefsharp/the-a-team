# Software policy: free, free-to-use, and open source

Date: 2026-12-18
Owner: factory-owner
Status: active

## Decision rule

Use software that is one of:

- open source, under an OSI-approved license;
- free to use, including a free tier or free hosted service; or
- explicitly approved for a named agent as a paid exception.

The default is **no paid-only tool, paid subscription, or prepaid credit**. A freemium service is allowed when the free tier covers the intended use and no paid seat/tier is required. If the intended use can require payment, treat it as paid and require the exception below.

Unknown license, unknown cost, or unknown status fails the policy check. Do not guess.

## Inventory

`docs/factory/software-inventory.yaml` is the canonical list. Each entry records:

- `id`, `name`, `kind`, `license`, `cost`, `status`, and `scope`;
- `limits` for free-plan or licensing limits;
- `evidence` for the approval or source used;
- `approved_by`, `approved_on`, and `review_by` for paid exceptions.

Allowed license values: `oss`, `free-to-use`, `proprietary`, `unknown`.
Allowed cost values: `free`, `paid`, `unknown`.
Allowed status values: `approved`, `approved-exception`, `blocked`.

Rules:

- `oss` or `free-to-use` with `free` and `approved` is allowed.
- `paid` requires `approved-exception` and a named-agent ledger entry with approval, cost cap, and review date.
- `unknown` fails.
- `blocked` fails.
- A paid exception with `scope: global`, `default`, or `*` fails. Paid exceptions are per named agent only.

## Agent provider ledger

`docs/factory/agent-provider-exceptions.yaml` records which named agent uses which provider and which inventory item covers it. This is an audit ledger, not a credential store.

When you set ChatGPT as a provider for an agent:

1. Add a paid `chatgpt-provider` inventory item with `status: approved-exception`, per-agent scope, approval, cost cap, and review date.
2. Set the provider in that Hermes profile/configuration.
3. Add one ledger entry for that named agent referencing the inventory item.
4. Run `make check-software-policy`.
5. Commit the inventory/profile/ledger change together and open a PR.

The ledger entry must include `agent`, `provider`, `inventory_ref`, `approved_by`, `approved_on`, `cost_cap`, and `review_by`. The agent name must not be `default`, `global`, or `*`. Do not put API keys, tokens, or connection strings in the ledger or this document.

The per-agent setup is deferred; see `todo-chatgpt-providers.md` for the fill-in template.

ChatGPT is therefore possible when explicitly configured for a named agent, with a recorded approval and review date. It is not a global default and it does not bypass the high-risk action rules.

## Enforcement

`make check-software-policy` and the CI job `software-policy` validate the inventory and ledger. The check fails on unknown cost/license/status, blocked items, unapproved paid entries, global paid scopes, expired reviews, or missing ledger records.

After the PR is merged, add `software-policy` to the required status checks on `main`. Admin bypass remains available.

## Boundaries

This gate validates the inventory and ledger. It is not a full dependency-license scanner; pair it with the existing OSS scanners when that lane is added. It does not replace secret scanning, high-risk approval, or human review.

Review the inventory when a plan changes, a free limit is reached, a provider changes, or a new agent/provider is added. Keep review dates current.

## Supply-chain integrity for MCP/skill additions

The A-Team does not install or configure any MCP server, external skill, or plugin without explicit approval and supply-chain review. Hermes supports MCP natively but it is unconfigured for the A-Team; Penpot MCP remains absent unless a real product needs visual design.

Rules:

- No MCP server, external skill, or plugin is added by default. Every addition requires a recorded human approval and supply-chain review.
- Servers must be pinned; no unpinned servers, empty allow-lists, or wildcard (`*`) MCP allow-lists.
- Paid providers or unapproved models require a per-named-agent exception recorded in `docs/factory/software-inventory.yaml` and `docs/factory/agent-provider-exceptions.yaml`, with approval, cost cap, and review date (see Agent provider ledger).
- The MCP/skill inventory is unchanged by this item: zero MCP servers, zero external skills, zero plugins installed.
- No secrets in commits; human approval required before any MCP, skill, or provider change.

## Rollback

Revert this PR to restore the previous policy. The ledger can be removed without deleting credentials.