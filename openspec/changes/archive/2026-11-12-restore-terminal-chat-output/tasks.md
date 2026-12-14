## 1. Terminal snapshot recovery

- [x] Add mapping and canonical/trailing-slash route regressions and record failure before implementation.
- [x] Recover assistant output_text from completed/incomplete snapshots without duplication, retaining delta fallback.
- [x] Run mapping/route regression suites, scoped lint and strict OpenSpec validation; record evidence.

Validation (2026-11-12): before the implementation, the new `terminal_output` selection
failed 12 cases (missing/partial text on mapping and both route variants), with 13
passing existing-contract cases. After the fix and additional exclusion/error/tool
coverage, the complete response mapping, Chat route and Chat bridge cleanup suites
pass 100 tests. Scoped Ruff check/format and diff whitespace checks pass. Pinned
OpenSpec 1.11.0 strict change validation and all 65 canonical specs pass.
Evidence logs: `/Users/ayusavin/.bb/thread-storage/thr_b8kj2aihc3/restore-terminal-chat-output-20261112/`
(`red.log`, `green.log`, `lint.log`, `openspec-change.log`, `openspec-specs.log`).
The 24-line response mapping patch matches the previously verified candidate; tests
are newly authored against the current workspace. No deployment or historical incident
causality is claimed. The owner retains this active change for integrated verification
with the gateway state-map/conformance update before archival.
