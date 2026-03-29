from __future__ import annotations

from contextlib import asynccontextmanager

import httpx

from betterprompt.main import create_app
from betterprompt.settings import Settings


@asynccontextmanager
async def client_for_proxy(settings: Settings):
    """Ajaa FastAPI-sovelluksen ilman lifespan-hookia; asettaa state:n kuten lifespan."""
    app = create_app(settings)
    http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(connect=30.0, read=600.0, write=30.0, pool=30.0),
        follow_redirects=True,
    )
    app.state.settings = settings
    app.state.http_client = http_client
    transport = httpx.ASGITransport(app=app)
    try:
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
    finally:
        await http_client.aclose()
