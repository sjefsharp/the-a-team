# Requirements Example — Sample Product

This file is a fixture for `make check-requirements`; replace it with a real product spec.

| ID | Type | Statement | Source | Acceptance criteria | Evidence IDs | Status | Ambiguity | Testability |
|---|---|---|---|---|---|---|---|---|
| FR-001 | functional | The system shall record a user login and show a session identifier. | BR-001 | AC-001, AC-002 | TEST-001, REVIEW-001 | approved | none | yes |
| NFR-001 | non-functional | The login response shall return in 500 ms or less under documented normal load conditions. | BR-001 | AC-003 | RUN-001 | approved | none | yes |
| FR-002 | functional | The system shall allow a user to log out and invalidate the session. | BR-001 | AC-004 | TEST-002, REVIEW-002 | approved | none | yes |