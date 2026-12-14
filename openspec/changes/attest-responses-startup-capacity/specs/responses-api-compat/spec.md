## ADDED Requirements

### Requirement: Responses startup model capacity errors provide bounded evidence

The public HTTP Responses endpoint MUST emit
`x-eff-codex-fallback-safe: capacity-before-create` on a startup HTTP error
only when each dispatched bridge attempt for the request can be matched to an
explicit model capacity rejection before creation, output, or usage. The request
MUST be account-neutral and have no explicit, inferred, or unresolved
continuity. The header MUST NOT change the operation's error envelope, status,
retry policy, or settlement.

#### Scenario: A fresh request receives typed model capacity rejections

- **GIVEN** a bridge request has no continuity and its payload can run independently
- **WHEN** the upstream sends a typed model capacity error for its sole pending first create
- **AND** the error reaches the client as a startup HTTP rejection
- **THEN** the response carries the capacity evidence header

#### Scenario: Unsafe attempts retain ordinary error handling

- **GIVEN** a request has continuity, a prior attempt with an unknown outcome, an accepted response, or usage
- **WHEN** that request receives a capacity error
- **THEN** the endpoint does not emit the capacity evidence header

#### Scenario: Other errors cannot authorize a model switch

- **WHEN** a request fails with quota, rate limit, generic server error, or transport error
- **THEN** the endpoint does not emit the capacity evidence header
