## Why

Non-streaming Chat conversion only collects text deltas. A completed Responses snapshot can contain the final assistant text even when deltas are absent or partial, producing empty or truncated Chat content.

## What Changes

- Prefer non-empty assistant-message output_text from completed/incomplete terminal snapshots in non-streaming Chat conversion.
- Preserve delta fallback when terminal text is absent or empty and avoid duplicating complete deltas.
- Cover canonical and trailing-slash ASGI Chat routes and preserve existing errors, tools, refusals, usage and IDs.

## Capabilities

### Modified Capabilities

- `chat-completions-compat`: non-streaming terminal output recovery.

## Impact

Only Chat response mapping, regression tests and its OpenSpec contract change. No routing, retry, transport, deployment or incident-causality claim.
