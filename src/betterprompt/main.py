from __future__ import annotations

from contextlib import asynccontextmanager

import httpx
import uvicorn
from fastapi import FastAPI

from betterprompt.routes.chat_completions import router as chat_router
from betterprompt.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = resolved
        app.state.http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(connect=30.0, read=600.0, write=30.0, pool=30.0),
            follow_redirects=True,
        )
        yield
        await app.state.http_client.aclose()

    app = FastAPI(lifespan=lifespan)
    app.include_router(chat_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()


def run() -> None:
    settings = Settings()
    uvicorn.run(app, host=settings.listen_host, port=settings.listen_port)
