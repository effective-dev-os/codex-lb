# Local evidence, 2026-11-12

The actual HTTP bridge dispatcher regression `test_http_bridge_ambiguous_created_output_never_reaches_waiting_sibling` failed in all four variants before the change: two anonymous event kinds, with the first created request visible or draining. The unresolved third request received the event. After the change, all four variants leave queues and per-request event accounting unchanged, record unmatched liveness, and still deliver a later explicitly identified event to the correct owner.

Validation passed: the complete cancellation/drain file (43 tests), adjacent relay/cancellation/terminal-spool/native-routing checks (68 tests), focused direct-WebSocket anonymous/archive checks (10 tests), Ruff check and formatting, and strict OpenSpec validation for this change.

The change preserves the existing timeout behavior for unmatched output. It prevents assignment of ambiguous bytes; it does not recover those bytes or guarantee a successful answer. It also does not establish the production incident's exact upstream event ordering. Same-lane concurrency and actual overlapping created response lifecycles remain separate incident evidence requirements.

Owner acceptance passed on 2026-11-12: 153 combined targeted regressions; conformance S21 and S24; and S24 with the required ten-check minimum. `tests/simulation/test_response_output_ownership_state.py` supplies eight deterministic state sequences and two old-matcher mutant checks, exercising created-event assignment, cancellation, ambiguous output rejection, explicit late output, restored unique ownership, and terminal settlement. Settlement persistence is mocked in this bounded state oracle.

Runtime readback confirms the bridge is enabled, auto/smart transport, gateway safe mode disabled, and no matching API-key transport override. Correlated calls share prompt-cache affinity and upstream WebSocket transport. Thirteen request/response marker mismatches are established within the same Daily workload; upstream created-event ordering and impact on other users remain unproven. Local acceptance does not authorize or claim deployment.
