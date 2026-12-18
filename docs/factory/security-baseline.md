# Security baseline

Repository: `sjefsharp/the-a-team` (private). Date: 2026-12-17.

## Applied with `gh-secure`

- Secret scanning push protection: `gh-secure` reported enabled on apply, but `gh secure status` still reports it as not enabled. Treat it as **unconfirmed** until the repository settings page shows it.
- Dependabot alerts: confirmed enabled.
- Dependabot security updates: confirmed enabled.

Result: 2/6 features confirmed by status; 1 additional feature reported enabled by `gh-secure` but not reflected in status.

## Could not be enabled

- Branch protection on `main`.
- Private vulnerability reporting.
- Code Scanning / CodeQL default setup.

`gh-secure` reported failures for these on this private repository. Dry-run said they would be enabled, but the apply step failed. Treat them as not enabled. Do not claim otherwise.

## Manual enablement attempts

Attempted on 2026-12-17:

- Branch protection on `main`: HTTP 403, requires GitHub Pro or a public repository.
- Private vulnerability reporting: HTTP 404; the endpoint/plan is unavailable.
- Secret scanning push protection: HTTP 404; status still reports it as not enabled.
- Code Scanning: not enabled; no change was made.

No settings were changed by these attempts. Treat all three blocked features as not enabled.

Likely causes to verify with the repository/org administrator:

- Private repository plan/features for branch protection and private vulnerability reporting.
- GitHub Secret Protection / Code Security entitlements for secret scanning and Code Scanning on a private/internal repository.
- Organization/enterprise policy or enforced configuration.
- Ambiguous permission or API errors, which `gh-secure` treats as blocking writes.

## Manual next steps

1. Open Settings → Rulesets / Branches for `main` and require pull requests, status checks, no force-push, and no branch deletion. Use a ruleset if available; avoid overlapping legacy branch protection.
2. Open Security → Code scanning and set up CodeQL/default setup if the plan/entitlement allows it.
3. Open Security → Private vulnerability reporting and enable a `SECURITY.md`/security policy if supported.
4. Re-run `gh secure status --repo sjefsharp/the-a-team` after any manual change.
5. Keep secret scanning push protection and Dependabot enabled; review alerts regularly.

## Guardrail

`gh secure --dry-run` is the default review path. Do not use `--yes` for all features on a private repository until the failed features are understood. Record before/after status and the reason for any manual change.