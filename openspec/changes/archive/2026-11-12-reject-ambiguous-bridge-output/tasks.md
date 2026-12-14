## 1. Implementation and verification

- [x] 1.1 Add a failing actual HTTP bridge dispatcher regression for two created requests and an unresolved sibling, including a draining created owner.
- [x] 1.2 Reject ambiguous anonymous output before unresolved/draining fallback.
- [x] 1.3 Verify explicit response ownership, unique created ownership, anonymous errors/terminals, telemetry, and cancellation regressions.
- [x] 1.4 Validate the OpenSpec change and record local evidence.
- [x] 1.5 Verify owner acceptance: 153 combined regressions, S21/S24, and ten ownership state-sequence checks including old-matcher mutants.
