# TODO: named-agent ChatGPT provider setup

Status: open — not configured yet.
Owner: factory-owner
Priority: later; only when a named agent actually needs ChatGPT.

Reason: the free/OSS/free-to-use policy and paid-exception gate are approved, but per-agent ChatGPT setup is deferred.

## When it is needed

1. Choose a named agent. Do not use `default`, `global`, or `*`.
2. Add a paid `chatgpt-provider` inventory item with `status: approved-exception`, per-agent scope, approval, cost cap, and review date.
3. Add a ledger entry for the named agent referencing that inventory item.
4. Set ChatGPT as the provider in the Hermes profile. Keep the credential in the Hermes vault/environment; never put it in the ledger or this file.
5. Run `make check-software-policy`; commit the inventory/profile/ledger change together and open a PR.

## Fill-in template

```yaml
# docs/factory/software-inventory.yaml (paid item)
  - id: chatgpt-provider
    name: ChatGPT provider
    kind: model-provider
    license: proprietary
    cost: paid
    status: approved-exception
    scope: per-agent
    limits: named agent only; no default/global; recorded cost cap and review date required
    approved_by: <owner>
    approved_on: <YYYY-MM-DD>
    review_by: <YYYY-MM-DD>
    evidence: <approval record>
```

```yaml
# docs/factory/agent-provider-exceptions.yaml
agents:
  - agent: <named-agent>
    provider: chatgpt
    inventory_ref: chatgpt-provider
    approved_by: <owner>
    approved_on: <YYYY-MM-DD>
    cost_cap: <cap>
    review_by: <YYYY-MM-DD>
```

Do not fill this in until you know the agent name, approval owner/date, cost cap, and review date. The checker requires all of them, plus a named-agent ledger entry for every paid inventory exception.