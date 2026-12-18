# SonarQube Cloud check

Decision: use SonarQube Cloud Free with automatic GitHub analysis. No Docker, no CI scanner, and no GitLeaks.

## Current state

- The repository is imported into SonarQube Cloud.
- Automatic analysis analyzes `main` and pull requests targeting `main`.
- The GitHub check is `SonarCloud Code Analysis`; it appears after at least one analysis has run.
- Add `SonarCloud Code Analysis` to `main` branch protection once the check is visible.

## Free-plan limits

- Public projects: unlimited analysis.
- Private projects: up to 50k LOC.
- Organization members: 5.
- Branch analysis: `main` only.
- Pull request analysis: only when the target is `main`.
- No custom quality profiles or custom quality gates.
- No SCA or Advanced SAST; CodeQL remains the security/static-analysis tool.
- No Docker and no `SONAR_TOKEN` for the automatic path.

## Workflow

1. Push a conventional branch and open a PR.
2. Wait for all existing checks plus `SonarCloud Code Analysis` to finish.
3. Fix any SonarQube issues or quality-gate failures; push again.
4. Require every check to be green before squash merge.
5. Keep `enforce_admins: false` so an admin can bypass when necessary.

The check name is `SonarCloud Code Analysis`, not `SonarQube Cloud`.