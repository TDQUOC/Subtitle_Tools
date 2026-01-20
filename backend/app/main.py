from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import router as api_router
from .config import ensure_data_dirs, settings
from .storage import job_storage
from .ws import router as ws_router


def create_app() -> FastAPI:
    app = FastAPI(title="SubtitlesTools", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api")
    app.include_router(ws_router)

    @app.on_event("startup")
    async def _startup() -> None:
        ensure_data_dirs()
        await job_storage.load()

    return app


app = create_app()
