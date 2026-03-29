import json

import httpx
import pytest
import respx

from betterprompt.settings import Settings
from tests.support import client_for_proxy


@pytest.mark.asyncio
@respx.mock
async def test_enrich_updates_last_user_before_upstream(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_zt_query(question: str, settings: Settings) -> str:
        _ = question, settings
        return json.dumps(
            {
                "answer": {
                    "answer": "Refaktoroi auth.py: säilytä julkiset signatuurit. Tuota diff + perustelut.",
                    "citations": [],
                },
                "verification_ok": True,
            },
            ensure_ascii=False,
        )

    monkeypatch.setattr(
        "betterprompt.pipeline.enrich.call_zt_query",
        fake_zt_query,
    )

    settings = Settings(
        upstream_base_url="https://upstream.test",
        mcp_argv_json=json.dumps(["placeholder"]),
        anthropic_api_key="dummy",
    )
    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={"ok": True}),
    )

    payload = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": "tee refaktorointi"}],
    }

    async with client_for_proxy(settings) as client:
        r = await client.post("/v1/chat/completions", json=payload)

    assert r.status_code == 200
    assert route.called
    upstream_body = json.loads(route.calls[0].request.content.decode())
    content = upstream_body["messages"][-1]["content"]
    assert isinstance(content, str)
    assert "tee refaktorointi" in content
    assert "Parannettu promptti (Databank AI)" in content
    assert "signatuurit" in content


@pytest.mark.asyncio
@respx.mock
async def test_enrich_disabled_no_mcp_argv(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[int] = []

    async def fake_zt_query(question: str, settings: Settings) -> str:
        calls.append(1)
        return "{}"

    monkeypatch.setattr("betterprompt.pipeline.enrich.call_zt_query", fake_zt_query)

    settings = Settings(upstream_base_url="https://upstream.test")
    route = respx.post("https://upstream.test/v1/chat/completions").mock(
        return_value=httpx.Response(200, json={}),
    )
    payload = {"model": "x", "messages": [{"role": "user", "content": "hei"}]}

    async with client_for_proxy(settings) as client:
        await client.post("/v1/chat/completions", json=payload)

    assert calls == []
    sent = json.loads(route.calls[0].request.content.decode())
    assert sent["messages"][-1]["content"] == "hei"
