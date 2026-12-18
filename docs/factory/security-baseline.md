# Security baseline

Repository: `sjefsharp/the-a-team` (public). Date: 2026-12-18.

## Current status

`gh secure status` reports all six features enabled:

- Branch protection
- Private vulnerability reporting
- Secret scanning push protection
- Dependabot alerts
- Dependabot security updates
- Code Scanning / CodeQL

## What changed

- The repository was made public on 2026-12-18. Before the change, a manual history and HEAD scan for common secret patterns found no obvious credentials; no third-party scanner was installed.
- `gh-secure` was applied. Its secret-scanning apply did not enable the base secret-scanning setting, so an explicit API patch enabled both `secret_scanning` and `secret_scanning_push_protection`.
- Branch protection on `main` requires a pull request, dismisses stale reviews, requires conversation resolution, and blocks force-push and branch deletion. It allows 0 approving reviews so solo PRs can self-merge after green checks. Required status checks: `agents-md`, `capability-check`, `communication-check`, `domain-check`, `git-workflow`, `doc-drift`, `Analyze (actions)`, `Analyze (python)`, `CodeQL`, `GitGuardian Security Checks`, `software-policy`, and `security-gate`. Required checks are not strict; branches do not need to be up to date before merging.
- Private vulnerability reporting is enabled on this public repository.
- CodeQL default setup is configured, and the setup run completed successfully.
- Dependabot alerts and security updates are enabled.

## Code scanning gate

- The four current open CodeQL alerts are `actions/missing-workflow-permissions` in `capability-check`, `communication-check`, `doc-drift`, and `domain`. Those workflows now declare `permissions: contents: read`.
- `make security-audit` reports open alerts read-only. `make check-security-alerts` fails on any open alert for `main` or a PR ref.
- `security-gate-check.yml` runs the gate on PRs and pushes to `main`. It waits for CodeQL/Analyze check runs to finish, so an incomplete analysis cannot pass as clean.
- The required `security-gate` check runs on PRs and after merge. The PR template records the audit result. Dismissals require reason, owner, and expiry; fixable permission issues should be fixed, not dismissed.

## Notes

- Public exposure includes the full git history. The manual scan is not a substitute for a dedicated scanner; if a secret is found later, rotate it and treat the exposure as public.
- Secret scanning validity checks and non-provider patterns remain disabled. They can be enabled later if the plan supports them.
- `delete_branch_on_merge` is false; the workflow deletes branches explicitly after merge.
- Branch protection currently requires a pull request but no status checks. Add required checks when the CI check names are stable.

## Earlier attempts (superseded)

Before the repository was public, these attempts failed or were unconfirmed:

- Branch protection: HTTP 403, requires GitHub Pro or a public repository.
- Private vulnerability reporting: HTTP 404.
- Secret scanning push protection: HTTP 404; status still reported it as not enabled.

No settings were changed by those earlier attempts.

## Manual next steps

1. Re-run `gh secure status --repo sjefsharp/the-a-team` after any plan/visibility change.
2. Add required status checks to branch protection when CI check names are stable.
3. Enable secret scanning validity checks and non-provider patterns if the plan supports them.
4. Review public alerts and dependabot updates regularly.
5. Keep `SECURITY.md`/private vulnerability reporting current.