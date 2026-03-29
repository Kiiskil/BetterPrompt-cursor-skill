import json

import httpx
import pytest
import respx

from betterprompt.settings import Settings
from tests.support import client_for_proxy


@pytest.mark.asyncio
@respx.mock
async def test_non_stream_forwards_identical_json_body() -> None:
    settings = Settings(upstream_base_url="https://upstream.test")
    payload = {"model": "gpt-4o", "messages": [{"role": "user", "content": "hei"}]}

    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(
            200,
            json={"id": "chatcmpl-1", "object": "chat.completion"},
        )
    )

    async with client_for_proxy(settings) as client:
        r = await client.post("/v1/chat/completions", json=payload)

    assert r.status_code == 200
    assert r.json()["id"] == "chatcmpl-1"
    assert route.called
    sent = route.calls[0].request
    assert json.loads(sent.content.decode()) == payload


@pytest.mark.asyncio
@respx.mock
async def test_upstream_api_key_sets_authorization() -> None:
    settings = Settings(
        upstream_base_url="https://upstream.test",
        upstream_api_key="secret-upstream",
    )
    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={}),
    )

    async with client_for_proxy(settings) as client:
        await client.post(
            "/v1/chat/completions",
            json={"model": "x", "messages": []},
            headers={"Authorization": "Bearer client-should-not-win"},
        )

    sent = route.calls[0].request
    assert sent.headers["authorization"] == "Bearer secret-upstream"


@pytest.mark.asyncio
@respx.mock
async def test_client_authorization_not_forwarded_by_default() -> None:
    settings = Settings(upstream_base_url="https://upstream.test")
    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={}),
    )

    async with client_for_proxy(settings) as client:
        await client.post(
            "/v1/chat/completions",
            json={"model": "x", "messages": []},
            headers={"Authorization": "Bearer should-not-reach-upstream"},
        )

    sent = route.calls[0].request
    assert "authorization" not in sent.headers


@pytest.mark.asyncio
@respx.mock
async def test_client_authorization_forwarded_when_opt_in() -> None:
    settings = Settings(
        upstream_base_url="https://upstream.test",
        upstream_forward_client_authorization=True,
    )
    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={}),
    )

    async with client_for_proxy(settings) as client:
        await client.post(
            "/v1/chat/completions",
            json={"model": "x", "messages": []},
            headers={"Authorization": "Bearer from-client"},
        )

    sent = route.calls[0].request
    assert sent.headers["authorization"] == "Bearer from-client"
