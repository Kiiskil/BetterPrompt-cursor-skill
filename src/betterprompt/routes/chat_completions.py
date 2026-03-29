from __future__ import annotations

import json

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import Response, StreamingResponse

from betterprompt.pipeline.enrich import enrich_chat_payload, payload_to_body
from betterprompt.upstream import (
    build_upstream_headers,
    chat_completions_url,
    proxy_chat_completions_json,
    proxy_chat_completions_stream,
)

router = APIRouter()


def _wants_stream(body: bytes) -> bool:
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return False
    if not isinstance(payload, dict):
        return False
    return bool(payload.get("stream"))


@router.post("/v1/chat/completions", response_model=None)
async def chat_completions(request: Request) -> Response | StreamingResponse:
    settings = request.app.state.settings
    client: httpx.AsyncClient = request.app.state.http_client
    body = await request.body()
    if settings.mcp_enrichment_enabled():
        try:
            parsed = json.loads(body)
            if isinstance(parsed, dict):
                enriched = await enrich_chat_payload(parsed, settings)
                body = payload_to_body(enriched)
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            pass

    url = chat_completions_url(settings)
    headers = build_upstream_headers(request, settings)

    if _wants_stream(body):
        return await proxy_chat_completions_stream(client, url, body, headers)
    return await proxy_chat_completions_json(client, url, body, headers)
