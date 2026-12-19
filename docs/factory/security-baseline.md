# Security baseline

Repository: `sjefsharp/the-a-team` (public). Date: 2026-12-19 (updated).

## Current status

`gh secure status` reports 5/6 features enabled:

- Private vulnerability reporting
- Secret scanning push protection
- Dependabot alerts
- Dependabot security updates
- Code Scanning / CodeQL

Branch protection is **not enabled**. One active repository ruleset, `main-protection`, enforces the required checks on `main`; it supersedes branch protection. The two secret-scanning sub-features (validity checks and non-provider patterns) remain disabled.

## What changed

- The repository was made public on 2026-12-18. Before the change, a manual history and HEAD scan for common secret patterns found no obvious credentials; no third-party scanner was installed.
- `gh-secure` was applied. Its secret-scanning apply did not enable the base secret-scanning setting, so an explicit API patch enabled both `secret_scanning` and `secret_scanning_push_protection`.
- Branch protection is not enabled. A repository ruleset, `main-protection`, is active and enforces 14 required checks on `main`.
- Private vulnerability reporting is enabled on this public repository.
- CodeQL default setup is configured, and the setup run completed successfully.
- Dependabot alerts and security updates are enabled.
- `make security-audit` currently reports 0 open code scanning alerts.

## Code scanning gate

- The current `make security-audit` reports 0 open code scanning alerts. An earlier baseline had four open `actions/missing-workflow-permissions` alerts; those workflows now declare `permissions: contents: read`.
- `make security-audit` reports open alerts read-only. `make check-security-alerts` fails on any open alert for `main` or a PR ref.
- `security-gate-check.yml` runs the gate on PRs and pushes to `main`. It waits for CodeQL/Analyze check runs to finish, so an incomplete analysis cannot pass as clean.
- The required `security-gate` check runs on PRs and after merge. The PR template records the audit result. Dismissals require reason, owner, and expiry; fixable permission issues should be fixed, not dismissed.

## Notes

- Public exposure includes the full git history. The manual scan is not a substitute for a dedicated scanner; if a secret is found later, rotate it and treat the exposure as public.
- Secret scanning validity checks and non-provider patterns remain disabled. They can be enabled later if the plan supports them.
- `delete_branch_on_merge` is true. The merged-branch workflow also deletes merged PR head branches explicitly after merge.
- Branch protection is not enabled. Confirm that the `main-protection` ruleset remains active and still carries the required checks after any repository settings change.

## Earlier attempts (superseded)

Before the repository was public, these attempts failed or were unconfirmed:

- Branch protection: HTTP 403, requires GitHub Pro or a public repository.
- Private vulnerability reporting: HTTP 404.
- Secret scanning push protection: HTTP 404; status still reported it as not enabled.

No settings were changed by those earlier attempts.

## Trust-boundary risk record (Hermes profiles)

Risk assessment date: 2026-12-19. Baseline: Hermes profiles are logical isolation boundaries, not automatic security principals. Shared credentials and shared OS/user access are residual risks for independent assurance.

### Risks

| ID | Risk | Impact | Likelihood | Residual risk |
|---|---|---|---|---|
| TBR-001 | Shared Git/GitHub credentials across profiles | A compromised profile inherits shared repo access | Medium | Record; compensating controls below |
| TBR-002 | Shared SSH/CLI cloud credentials across profiles | Scope blast radius if one profile is compromised | Medium | Record; scoped credentials where feasible |
| TBR-003 | Shared OS/user access across profiles | Profiles share host/user privileges; no automatic independent assurance | High | Record; OS-level isolation is the boundary |
| TBR-004 | Profiles treated as security principals by assumption | Misleading assurance; incident response gaps | Medium | Document limitation; human acceptance recorded |

### Compensating controls

- Least privilege: grant minimum capability per profile; no wildcard permissions.
- Separation of duties: independent review by a different role for acceptance; high-risk actions require explicit human approval (T0 propose-only preserved).
- Scoped credentials: use short-lived/scoped tokens where the platform supports it; prefer per-operation scoping over long-lived shared secrets.
- Fail-closed: unauthorized security-sensitive actions are blocked by approval gates; no unattended production/external writes.
- Supply-chain gating: MCP/skill installs gated by item 06; no unpinned servers or wildcard allow-lists.
- Code scanning gate: `make check-security-alerts` blocks merge on open alerts (0 open today).

### Limitations and residual risk

- Technical enforcement for profile-level credential isolation is not available in the current Hermes/OS setup; profiles share the host/user boundary. Residual risk remains for shared credentials and shared OS access.
- Where technical enforcement is unavailable, this record documents the limitation, the compensating controls above, and the residual risk. No credential rotation, production access, or infrastructure changes are made under this item.
- Residual-risk acceptance: recorded by human review at item completion; any unresolved high-risk finding must have an explicit compensating control or explicit human acceptance before merge.

Security controls: no secrets in commits; approval gates remain; MCP/skill supply-chain gated by item 06.

## Manual next steps

1. Re-run `gh secure status --repo sjefsharp/the-a-team` after any plan/visibility change.
2. Confirm the `main-protection` ruleset remains active and carries the required checks on `main`.
3. Enable secret scanning validity checks and non-provider patterns if the plan supports them.
4. Review public alerts and dependabot updates regularly.
5. Keep `SECURITY.md`/private vulnerability reporting current.