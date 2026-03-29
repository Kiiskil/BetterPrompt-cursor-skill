import json

import httpx
import pytest
import respx

from betterprompt.settings import Settings
from tests.support import client_for_proxy


@pytest.mark.asyncio
@respx.mock
async def test_stream_forwards_raw_chunks() -> None:
    settings = Settings(upstream_base_url="https://upstream.test")
    payload = {"model": "gpt-4o", "messages": [], "stream": True}
    stream_body = b'data: {"id":"1"}\n\ndata: {"id":"2"}\n\ndata: [DONE]\n\n'

    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(
            200,
            content=stream_body,
            headers={"content-type": "text/event-stream"},
        )
    )

    async with client_for_proxy(settings) as client:
        async with client.stream(
            "POST",
            "/v1/chat/completions",
            json=payload,
        ) as r:
            assert r.status_code == 200
            collected = b"".join([chunk async for chunk in r.aiter_bytes()])

    assert collected == stream_body
    assert route.called
    sent = route.calls[0].request
    assert json.loads(sent.content.decode()) == payload
