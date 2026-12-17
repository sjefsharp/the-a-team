# Provisional Context Map

Status: provisional. This map supports DDD-lite. It is not a final enterprise architecture.

## Current context

### factory-operations

Owns the team workspace and factory lifecycle: intake, discovery/design, scaffold/generate, build/test/validate, release/operate, and factory improvement. It owns factory artifacts, templates, product briefs/specs, workflows, quality gates, and the factory/team term register.

## Future contexts

One product context per product when a real use case and domain owner exist. A product context owns that product's domain language and model. It should not be created now. Candidate future contexts may include web, mobile, API/backend, data/AI, and internal tools, but those are archetypes, not contexts until a use case exists.

## Relationships

- **factory-operations to product context:** published language. factory-operations publishes product briefs/specs, template versions, acceptance/risk contracts, and build/release interfaces. The product context consumes them and reports acceptance, operations, and feedback.
- **product context to factory-operations:** customer/supplier feedback. Product outcomes, incidents, and upgrade needs inform factory improvements.
- **Between product contexts:** separate by default. Do not share a database, domain model, or internal schema. Use explicit integration contracts only when a real need exists.

No shared kernel or shared database is assumed. A shared kernel would need a deliberate owner, contract, and change process.

## Boundaries

- **Inside factory-operations:** team/workflow vocabulary, factory templates, release/rollback concepts, quality gates, audit events, and the domain register itself.
- **Inside a future product context:** users, core business rules, product states, product-specific invariants, and product language.
- **Outside both:** build artifacts, secrets, production data, and third-party assets. Those have their own storage and access rules.

## DDD-lite rule

Start with this map and the discovery brief. Add a model note only when a real workflow is selected. Do not create product contexts or product terms before a use case. Do not force a full model onto the factory workspace.

## Open questions

- Whether factory operations should split product intake from platform/factory delivery.
- Whether the template catalog needs its own context.
- Who owns product contexts later and what approval path creates them.