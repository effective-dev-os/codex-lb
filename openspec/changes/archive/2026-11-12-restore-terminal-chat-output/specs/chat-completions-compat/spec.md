## ADDED Requirements

### Requirement: Recover terminal assistant text for non-streaming Chat completions

For non-streaming Chat completions, the service MUST use non-empty `output_text` text from assistant `message` items in `response.completed` or `response.incomplete` terminal `output`, in item and content order. This complete snapshot MUST replace collected text deltas rather than append to them. If no non-empty eligible terminal text exists, the service MUST retain collected text deltas. Reasoning, non-assistant messages and other content types MUST NOT contribute terminal text. The service MUST preserve terminal errors, tool calls, refusal deltas, usage, response IDs and incomplete finish reasons. This behavior MUST apply to canonical and trailing-slash Chat routes.

#### Scenario: Completed terminal output without deltas

- **WHEN** a non-streaming Chat request receives a completed terminal snapshot containing assistant output text and no text deltas
- **THEN** the Chat assistant content equals that terminal text

#### Scenario: Partial or complete deltas precede terminal output

- **WHEN** a completed or incomplete snapshot contains final assistant output text after absent, partial or complete text deltas
- **THEN** the Chat content equals the final snapshot text exactly once
- **AND** the incomplete finish reason and terminal usage and ID are preserved

#### Scenario: Terminal output has no eligible text

- **WHEN** terminal output is absent, empty, reasoning-only, non-assistant or has empty assistant text
- **THEN** the Chat content falls back to collected text deltas
