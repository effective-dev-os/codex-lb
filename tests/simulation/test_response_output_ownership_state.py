from __future__ import annotations

import asyncio
import contextlib
import json
import random
from collections import Counter, deque
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import AsyncMock

import anyio
import pytest

from app.core.clients.proxy_websocket import UpstreamWebSocket
from app.db.models import AccountStatus
from app.modules.proxy import service as proxy_service

pytestmark = pytest.mark.unit


async def _run_output_ownership_sequence(seed: int, *, cancel_before_ambiguity: bool) -> None:
    rng = random.Random(seed)
    service = proxy_service.ProxyService(cast(Any, contextlib.nullcontext()))
    # Settlement persistence is outside this oracle; production dispatch, queue
    # publication, response assignment and downstream detach remain live.
    finalize = AsyncMock()
    service._finalize_websocket_request_state = cast(Any, finalize)
    requests = {
        owner: proxy_service._WebSocketRequestState(
            request_id=f"req-{owner}",
            model="gpt-5.5",
            service_tier=None,
            reasoning_effort=None,
            api_key_reservation=None,
            started_at=1.0,
            awaiting_response_created=True,
            event_queue=asyncio.Queue(),
            transport="http",
            skip_request_log=True,
        )
        for owner in "ABC"
    }
    queues = {owner: request.event_queue for owner, request in requests.items()}
    history: dict[str, list[dict[str, Any]]] = {owner: [] for owner in requests}
    session = proxy_service._HTTPBridgeSession(
        key=proxy_service._HTTPBridgeSessionKey("prompt_cache", f"ownership-{seed}", None),
        headers={},
        affinity=proxy_service._AffinityPolicy(
            key=f"ownership-{seed}", kind=proxy_service.StickySessionKind.CODEX_SESSION
        ),
        request_model="gpt-5.5",
        account=cast(Any, SimpleNamespace(id="account-ownership", status=AccountStatus.ACTIVE)),
        upstream=cast(UpstreamWebSocket, SimpleNamespace(close=AsyncMock())),
        upstream_control=proxy_service._WebSocketUpstreamControl(),
        pending_requests=deque(requests.values()),
        pending_lock=anyio.Lock(),
        response_create_gate=asyncio.Semaphore(1),
        queued_request_count=3,
        last_used_at=1.0,
        idle_ttl_seconds=120.0,
    )

    def observe() -> None:
        for owner, queue in queues.items():
            assert queue is not None
            while not queue.empty():
                block = queue.get_nowait()
                if block is None:
                    continue
                payload = proxy_service.parse_sse_data_json(block)
                assert isinstance(payload, dict)
                history[owner].append(payload)
                serialized = json.dumps(payload)
                for marker in ("AMBIGUOUS", "A_LATE", *(f"OWNED_{other}" for other in requests if other != owner)):
                    assert marker not in serialized, f"foreign output request={owner} marker={marker} seed={seed}"
                response = payload.get("response", {})
                response_id = payload.get("response_id") or response.get("id")
                if response_id is not None:
                    assert response_id == f"resp-{owner}", f"foreign response request={owner} seed={seed}"
                item_id = payload.get("item_id") or payload.get("item", {}).get("id")
                if item_id is not None:
                    assert item_id == f"msg-{owner}", f"foreign item request={owner} seed={seed}"

    async def dispatch(event_type: str, **fields: Any) -> None:
        await service._process_http_bridge_upstream_text(session, json.dumps({"type": event_type, **fields}))
        observe()

    async def created(owner: str) -> None:
        await dispatch("response.created", response={"id": f"resp-{owner}", "status": "in_progress", "output": []})
        assert requests[owner].response_id == f"resp-{owner}"

    async def completed(owner: str) -> None:
        await dispatch(
            "response.completed",
            response={
                "id": f"resp-{owner}",
                "status": "completed",
                "output": [
                    {
                        "id": f"msg-{owner}",
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": f"OWNED_{owner}"}],
                    }
                ],
            },
        )

    async def cancel_a() -> None:
        assert await service._detach_http_bridge_request(session, request_state=requests["A"])
        assert requests["A"].draining_until_terminal
        assert requests["A"].event_queue is None
        assert session.upstream_control.retire_after_drain
        assert not session.closed  # B and C still own this generation.

    await created("A")
    await created("B")
    owners = list("AB")
    rng.shuffle(owners)
    for owner in owners:
        await dispatch(
            "response.output_item.added",
            response_id=f"resp-{owner}",
            output_index=0,
            item={"id": f"msg-{owner}", "type": "message", "role": "assistant", "content": []},
        )
    rng.shuffle(owners)
    for owner in owners:
        await dispatch(
            "response.output_text.delta",
            response_id=f"resp-{owner}",
            item_id=f"msg-{owner}",
            delta=f"OWNED_{owner}",
        )

    if cancel_before_ambiguity:
        await cancel_a()
    # Both created responses are still pending, even if A is draining; C's
    # unresolved response.create cannot make anonymous output belong to C.
    ambiguous_frames = [
        (
            "response.output_item.added",
            {
                "item": {
                    "id": "msg-unknown",
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "AMBIGUOUS"}],
                }
            },
        ),
        ("response.output_text.delta", {"item_id": "msg-unknown", "delta": "AMBIGUOUS"}),
    ]
    for event_type, fields in ambiguous_frames:
        before = {owner: len(events) for owner, events in history.items()}
        await dispatch(event_type, **fields)
        assert {owner: len(events) for owner, events in history.items()} == before
    assert history["C"] == []
    if not cancel_before_ambiguity:
        await cancel_a()

    await dispatch("response.output_text.delta", response_id="resp-A", item_id="msg-A", delta="A_LATE")
    await completed("B")
    await created("C")
    await dispatch("response.output_text.delta", response_id="resp-C", item_id="msg-C", delta="OWNED_C")
    await dispatch("response.output_text.delta", item_id="msg-unknown", delta="AMBIGUOUS")
    await completed("A")
    # Once A drains, C is the unique created owner: anonymous output becomes
    # determinable and must be delivered rather than blanket-dropped.
    await dispatch("response.output_text.delta", item_id="msg-C", delta="C_UNIQUE")
    await completed("C")

    for owner, events in history.items():
        assert [event["delta"] for event in events if event["type"] == "response.output_text.delta"] == (
            [f"OWNED_{owner}", "C_UNIQUE"] if owner == "C" else [f"OWNED_{owner}"]
        )
        assert sum(event["type"] == "response.created" for event in events) == 1
        assert sum(event["type"] == "response.completed" for event in events) == int(owner != "A")
    assert not session.pending_requests
    assert session.queued_request_count == 0
    assert Counter(call.args[0].request_id for call in finalize.await_args_list) == Counter(
        {f"req-{owner}": 1 for owner in requests}
    )


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("cancel_before_ambiguity", [False, True])
async def test_bridge_output_ownership_state_sequences(seed: int, cancel_before_ambiguity: bool) -> None:
    await _run_output_ownership_sequence(seed, cancel_before_ambiguity=cancel_before_ambiguity)


@pytest.mark.parametrize("cancel_before_ambiguity", [False, True])
async def test_bridge_output_ownership_state_rejects_old_matcher(
    monkeypatch: pytest.MonkeyPatch, cancel_before_ambiguity: bool
) -> None:
    matcher = proxy_service._match_websocket_request_state_for_anonymous_event

    def old_matcher(pending_requests: Any, **kwargs: Any) -> Any:
        # Before the ambiguity guard, multiple created owners fell through to
        # the unresolved/draining fallback, which assigns their output to C.
        if kwargs.get("event_type", "").startswith("response.output"):
            if sum(request.response_id is not None for request in pending_requests) > 1:
                kwargs["event_type"] = None
        return matcher(pending_requests, **kwargs)

    monkeypatch.setattr(proxy_service, "_match_websocket_request_state_for_anonymous_event", old_matcher)
    with pytest.raises(AssertionError, match="foreign output request=C marker=AMBIGUOUS"):
        await _run_output_ownership_sequence(0, cancel_before_ambiguity=cancel_before_ambiguity)
