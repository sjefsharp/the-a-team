---
status: implemented
owner: factory-owner
review: 2026-12-18
---

# Profile hook inheritance

## Problem

`default` has 21 configured shell hooks and passes `hermes hooks doctor`. The six specialist profiles (`architect`, `cos`, `factory-owner`, `platform`, `reviewer`, `swe`) have empty hook configuration. `hermes -p <profile> hooks doctor` reports “No shell hooks configured.”

That means quality, communication, capability, ambition, documentation-drift, and comment-policy guards are not consistently enforced across the team. A profile is a separate Hermes home; hooks are not inherited from `default`.

## Options

1. **Per-profile hook bootstrap** — render one canonical hook manifest and apply it to each profile with `hermes -p <profile> config set` or an approved setup command. Verify with `hooks doctor` and synthetic payloads. Pros: one source, explicit per-profile enforcement. Cons: profile config becomes generated; needs backups and rollback.
2. **Shared runtime hook directory** — point profiles at a shared hooks directory or use a profile wrapper. Pros: less duplication. Cons: Hermes profile loading behavior must be verified; a symlink or include may not be supported or may bypass per-profile isolation.
3. **Manual profile configuration** — copy hook entries by hand. Pros: simple. Cons: drift and missed profiles; not durable.

## Recommendation

Use option 1 with a dry-run-first bootstrap.

- Keep the canonical command list in one repo manifest, not six copies.
- Generate per-profile config through the documented `hermes -p <profile> config set` path; do not hand-edit `config.yaml`.
- Back up each profile config before applying.
- Apply to one profile first, run `hermes -p <profile> hooks doctor`, and run a synthetic payload that should emit and one that should not.
- If that profile passes, apply to the rest in a controlled order.
- Require allowlist entries for exact commands and current script mtimes.
- Record the decision, profile list, verification, and rollback path.

## Acceptance criteria for implementation

- Every active profile shows the intended hooks in `hermes -p <profile> hooks doctor`.
- No profile has duplicate or stale hook entries.
- Synthetic payloads prove each guard fires or stays silent as designed.
- `hermes hooks doctor` is clean for `default` and every profile.
- A rollback path restores a profile config from backup without losing unrelated settings.
- Profile isolation and tool sets are unchanged.

## Non-goals

- Do not change models, tools, skills, or profile isolation.
- Do not create new profiles.
- Do not auto-merge the bootstrap or assume a pass without doctor/synthetic checks.

## Status

Implemented. `scripts/profile_hooks.py` copies the default hook mapping into each profile and merges the root allowlist entries. All seven profiles report `All shell hooks look healthy`.

Usage:

```sh
make profile-hooks-dry-run
make profile-hooks-apply
make profile-hooks-rollback
```

`apply` backs up each profile config/allowlist under `~/.hermes/backups/profile-hooks/<timestamp>/`, runs `hermes -p <profile> config set --force hooks ...`, merges allowlist entries, and verifies with `hermes -p <profile> hooks doctor`. It applies one profile at a time and stops on failure. `--only <profile>` limits the run.

Rollback restores the latest timestamped backups for the selected profiles.