import httpx
import pytest

from betterprompt.main import create_app
from betterprompt.settings import Settings


@pytest.mark.asyncio
async def test_health() -> None:
    app = create_app(Settings(upstream_base_url="https://upstream.test"))
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
