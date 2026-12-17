# ADR-0003: Capability Mapping and Profile Creation Autonomy

Status: accepted.

## Context

The team approved a continuous capability-mapping steward. It must map work and demand to Hermes profiles, skills, hooks, tools, and processes; detect missing capabilities that need a profile, bot, or agent; and create new profiles only within an explicit autonomy policy. The current profiles and skills are installed, but there is no canonical registry or decision procedure yet.

## Decision

1. Add `docs/factory/capability-map.yaml` as the canonical capability registry. `docs/factory/capability-map.md` is generated.
2. Add `scripts/capability_map.py` for validate, generate, scan, propose, and register. Add `scripts/capability_hook.py` for session-start scans, delegation prompts, tool-gap candidates, and metadata-only observation.
3. Default autonomy is T0: propose-only. The steward records a decision and does not create a profile.
4. T1 permits bounded auto-create only for low-risk internal profiles with no credentials, no external messaging, and no production tools, after a dry run and notification.
5. T2 or high-risk creation, including credentials, external access, production tools, and meaningful cost, requires explicit human approval.
6. Reuse existing profiles, skills, hooks, tools, and assignments before creating a new profile. Do not create a profile for a one-off task or a style preference.
7. The scanner reports unknown when CLI evidence is incomplete; it does not treat missing output as proof of absence.
8. Capability creation is a reviewable change. Record demand/evidence, assets checked, gap type, minimal fix, risk, approval, owner, test, and rollback.
9. Add CI and Make targets for registry validation, generated-file freshness, scanner checks, and hook/scanner tests.

## Consequences

- The team has a single capability map and an audit trail instead of informal bot creation.
- T0 prevents accidental profile sprawl; T1 allows limited internal automation only with explicit policy.
- High-risk creation remains gated by human approval.
- The steward adds operational overhead, so the registry must be maintained and reviewed.
- Scanner/CLI behavior can change; unknown results and stale evidence are explicit limitations.

## Alternatives considered

- Autonomous creation on every gap. Rejected: it risks profile sprawl, credential exposure, cost, and unclear ownership.
- A manual, undocumented process. Rejected: it will drift and cannot be audited.
- A registry with no scanner. Rejected: the map would become stale quickly.
- A hard block on all creation. Rejected: it removes useful automation for clearly low-risk internal profiles.

## Related

- `docs/factory/capability-map.yaml`
- `docs/factory/capability-map.md`
- `docs/factory/capability-map.md` manifest entry
- `skills/capability-mapping-steward/SKILL.md`
- `scripts/capability_map.py`
- `scripts/capability_hook.py`
- `docs/factory/adr/0001-monorepo-factory.md`
- `docs/factory/adr/0002-ddd-and-ubiquitous-language-scope.md`