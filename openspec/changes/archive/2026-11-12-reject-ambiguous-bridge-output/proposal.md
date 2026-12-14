# Change: reject-ambiguous-bridge-output

## Why

When two pending requests already have response IDs, anonymous output cannot be attributed to either request. The existing matcher falls through to the sole unresolved sibling or a draining request, delivering another request's output to that owner. The actual HTTP bridge dispatcher reproduces this with two created requests and one waiting request. Production source hashes match the affected matcher, but occurrence in the reported incident is not established.

## What Changes

- Leave anonymous response output unmatched whenever multiple pending requests have response IDs, including draining requests.
- Preserve the unique created owner, explicit response-ID matching, anonymous terminal/error matching, telemetry, and the existing no-created-owner fallback.
- Extend dispatcher coverage to overlapping created requests with waiting and draining siblings.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `responses-api-compat`: reject ambiguous anonymous output ownership.

## Impact

Only the shared WebSocket anonymous output matcher changes. No settings, schema, dependencies, transport selection, settlement rules, or deployment change. Unmatched HTTP bridge frames retain the existing liveness diagnostics and request timeout behavior. This extends the earlier `route-anonymous-output-frames-to-created-response` change, which explicitly excluded overlapping-created arrangements with further siblings.
