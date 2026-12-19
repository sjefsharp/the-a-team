# Product Engineering & Product Design

## Scope and standard basis

This file defines the Product Engineering capability, the design-to-implementation workflow, accessibility/responsive checks, and traceability for product work. It is scoped to factory and product workspaces; it is not a certification or a claim that every product needs Penpot or a dedicated design profile.

Use recognized references where applicable, including WCAG 2.2 AA for web accessibility, mobile-first responsive design guidance, and design-system practices. No certification or full-conformance claim is made. Penpot via MCP is a tooling gap, not a default dependency.

## Capability decision

- New capability: `product-engineering` — Product engineering and product design.
- Decision: reuse existing profiles for the design/implementation/review workflow. Do not create a new profile by default.
- Assets: `profile:architect` for design/domain/UX direction, `profile:swe` for implementation/build/test, `profile:reviewer` for independent accessibility/responsive/review, and `skill:ddd-modeling` for domain alignment.
- Gap: Penpot via MCP is not installed/configured. If a real product needs it, propose a tool/process asset under T0 with human approval; do not create a profile without approval. Design/implementation work can proceed with documented design artifacts and manual review.
- Owner: `architect`.

## Design-to-implementation workflow

1. **Discovery/brief** — product sponsor defines problem, users, outcome, scope/non-goals, constraints, and acceptance criteria. Keep the product brief authoritative for scope/acceptance.
2. **UX/design** — architect/owner defines user journeys, information architecture, responsive layout, interaction states, design-system tokens/components, and accessibility requirements. Record design IDs (`DES-###`).
3. **Specification** — update the versioned spec and requirements; map design and implementation work to requirements and acceptance criteria. No implementation before the spec/acceptance baseline is approved.
4. **Implementation** — swe implements against the approved spec/design; record implementation IDs (`IMP-###`) and test/evidence IDs.
5. **Verification** — run functional, accessibility, responsive, performance, and regression checks relevant to the change. Record `TEST-###`, `RUN-###`, or `OBS-###` evidence.
6. **Independent review** — reviewer checks design/implementation traceability, accessibility/responsive results, acceptance coverage, and risk. No self-review-only acceptance for high-risk work.
7. **Acceptance/release/operations** — record evidence, release/rollback notes, and learnings. Update the spec/change history when scope or design changes.

## Accessibility/responsive checks

Use WCAG 2.2 AA as a documented reference for web work where applicable:

- Keyboard access and visible focus; screen-reader semantics and labels.
- Text/UI contrast, reflow/zoom, and target size (WCAG 2.2 SC 2.5.8 minimum: at least 24×24 CSS pixels unless an exception applies).
- Mobile-first responsive layout: breakpoints, content reflow, touch targets, orientation, and no horizontal loss at supported widths.
- Motion/reduced-motion preferences, error identification, and status messages.
- Design-system tokens/components: states, variants, responsive behavior, accessibility metadata, and consistent spacing/color/type.

Record each check with a `DES-###` ID and evidence IDs. `not-applicable` is allowed only with a reason; otherwise `pass`/`fail` must have evidence or follow-up.

## Traceability

Use explicit links:

`BR-001 -> FR-001/NFR-001 -> DES-001/DES-002 -> IMP-001 -> AC-001/AC-002/AC-003 -> TEST-001/REVIEW-001/RUN-001`.

- Every requirement that affects design or implementation must map to at least one design/implementation item and at least one acceptance criterion.
- Every acceptance criterion must map to a design/implementation item and to evidence when approved/verified.
- A broken or missing link is a review/CI finding; an accepted design/implementation with no evidence is not accepted.

## Administrative overhead and reuse

- One PR per checklist item; no new profile/skill/hook or external service for this capability decision.
- Reuse the product brief template, spec template/process, requirements template, docs manifest/drift process, and CI/Make targets.
- Add only the example/validator needed for the design/implementation traceability fixture; do not build a new tool platform.
- Record check runtime/review effort in the PR when measured.
- The capability registry is reassessed in item 16; this change does not create a profile or hook.

## Validation

Run:

```sh
make check-product-engineering
```

This validates `docs/factory/product-engineering-example.md` with `scripts/product_engineering_docs.py` and runs the example unit tests. It checks metadata, strict real dates, bidirectional traceability, and accessibility/responsive checklist rows, including `not-applicable` requiring a Reason. It is a structural check; human/architect/reviewer review still checks necessity, completeness, ambiguity, and trace quality.