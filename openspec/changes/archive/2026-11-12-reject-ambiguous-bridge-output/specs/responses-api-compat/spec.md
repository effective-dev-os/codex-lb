## ADDED Requirements

### Requirement: Ambiguous anonymous response output has no request owner

When an upstream `response.*` output event without a response ID arrives and more than one pending request already has a response ID, the shared WebSocket ownership matcher MUST leave the event unmatched. Created requests that are draining after downstream cancellation MUST count toward this ambiguity. The matcher MUST NOT fall back to an unresolved or draining sibling. The HTTP bridge MUST NOT publish the ambiguous event to any request's downstream queue or attribute its response-event accounting to a request; existing unmatched upstream liveness handling SHALL remain in effect.

Explicit response-ID matching, unique created-owner matching, anonymous terminal/error matching, vendor telemetry, and the existing fallback when no pending request has a response ID SHALL remain unchanged.

#### Scenario: Two created responses cannot contaminate a waiting sibling

- **GIVEN** requests A and B on one bridge have response IDs and request C is waiting for `response.created`
- **WHEN** an anonymous `response.output_item.added` or `response.output_text.delta` arrives
- **THEN** none of the three downstream queues receives the ambiguous event
- **AND** no request gains response-event accounting or visible-output state
- **AND** all requests remain pending and unmatched upstream liveness is recorded

#### Scenario: Cancellation does not make ambiguous output attributable

- **GIVEN** two pending requests have response IDs and one is draining after downstream cancellation
- **AND** an unresolved sibling is waiting for its own response
- **WHEN** an anonymous output event arrives
- **THEN** the event remains unmatched instead of being assigned to the visible or draining request

#### Scenario: Explicit ownership remains usable during overlap

- **GIVEN** two created requests and one unresolved sibling share a bridge
- **WHEN** an output event carries the first request's response ID
- **THEN** only that request receives and accounts for the event
