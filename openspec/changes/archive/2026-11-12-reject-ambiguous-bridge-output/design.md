## Context

See `proposal.md` for the demonstrated ownership failure. HTTP bridge delivery and direct WebSocket attribution share one anonymous-event matcher, while explicitly identified events already use response-ID matching.

## Goals / Non-Goals

The ownership decision must reject ambiguity without changing request admission, response-create gate release, retries, or terminal settlement. Recovering ambiguous bytes or proving the production incident's event ordering is outside this local change.

## Decisions

After finding multiple created owners, return no owner before the unresolved/draining fallback. Include draining owners because their upstream output remains possible until terminal settlement. Guessing the unresolved sibling or the first created request cannot establish ownership. Serializing all requests would change concurrency and admission; adding item-ID tracking would require a separate lifecycle contract.

Preserve unique created-owner matching and explicit response-ID matching. Keep anonymous errors, terminal events, telemetry, and zero-created-owner behavior unchanged. Existing unmatched liveness diagnostics expose dropped ambiguous HTTP bridge frames.

## Risks / Trade-offs

Ambiguous output remains unavailable and may cause the existing request timeout. The guard prevents foreign output delivery; it does not promise successful output recovery. Dispatcher and state-sequence tests cover visible and draining owners, later explicit delivery, restored unique ownership, and exactly-once mocked terminal settlement. Mutation tests reject the old fallback behavior.
