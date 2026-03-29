from __future__ import annotations

import httpx
from fastapi import Request
from fastapi.responses import Response, StreamingResponse

from betterprompt.settings import Settings


def chat_completions_url(settings: Settings) -> str:
    return f"{settings.upstream_base_url.rstrip('/')}/v1/chat/completions"


def build_upstream_headers(request: Request, settings: Settings) -> dict[str, str]:
    headers: dict[str, str] = {
        "Content-Type": request.headers.get("content-type") or "application/json",
    }
    if settings.upstream_api_key:
        headers["Authorization"] = f"Bearer {settings.upstream_api_key}"
    elif settings.upstream_forward_client_authorization:
        if auth := request.headers.get("authorization"):
            headers["Authorization"] = auth
    return headers


async def proxy_chat_completions_json(
    client: httpx.AsyncClient,
    url: str,
    body: bytes,
    headers: dict[str, str],
) -> Response:
    upstream = await client.post(url, content=body, headers=headers)
    content_type = upstream.headers.get("content-type", "application/json")
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=content_type,
    )


async def proxy_chat_completions_stream(
    client: httpx.AsyncClient,
    url: str,
    body: bytes,
    headers: dict[str, str],
) -> StreamingResponse:
    """Streamaa ylävirran rungon tavuina. Yhteys pysyy auki koko generaattorin ajan."""

    async def stream_gen():
        async with client.stream("POST", url, content=body, headers=headers) as upstream:
            async for chunk in upstream.aiter_bytes():
                yield chunk

    return StreamingResponse(
        stream_gen(),
        media_type="text/event-stream; charset=utf-8",
    )
