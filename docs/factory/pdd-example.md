# Proof-Driven Development Example — Order Confirmation Invariant

PDD ID: PDD-001
Version: 0.1.0
Status: draft
Owner: architect
Trigger: acceptance-chain ordering invariant must hold under retries
Scope: pure order-confirmation state transition; out of scope: UI, network, deployment
Method: property-based test
Proof/Test IDs: TEST-003
Evidence: TEST-003, REVIEW-004
Conclusion: property test passes for generated inputs; it does not prove deployment or UI behavior.

This fixture is valid for `make check-pdd`; replace it with a real PDD evaluation note.

## Evaluation note

The invariant "confirmed orders are never re-confirmed with a different total" was specified as a property over generated inputs. The property test passed for 10,000 generated cases. This is scoped evidence for the state-transition function only; it is not a proof of the full product.

## Traceability

`BR-001 -> AC-001 -> PDD-001 -> TEST-003 -> REVIEW-004`.