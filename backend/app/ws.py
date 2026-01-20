from __future__ import annotations

import asyncio
from typing import Any, Dict, Set

from fastapi import APIRouter, WebSocket
from starlette.websockets import WebSocketDisconnect

from .storage import job_storage

router = APIRouter()


class JobWsManager:
    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, job_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.setdefault(job_id, set()).add(websocket)

    async def disconnect(self, job_id: str, websocket: WebSocket) -> None:
        async with self._lock:
            conns = self._connections.get(job_id)
            if not conns:
                return
            conns.discard(websocket)
            if not conns:
                self._connections.pop(job_id, None)

    async def broadcast(self, job_id: str, payload: Dict[str, Any]) -> None:
        async with self._lock:
            conns = list(self._connections.get(job_id, set()))

        if not conns:
            return

        dead: Set[WebSocket] = set()
        for ws in conns:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.add(ws)

        if dead:
            async with self._lock:
                current = self._connections.get(job_id, set())
                current.difference_update(dead)
                if not current:
                    self._connections.pop(job_id, None)


ws_manager = JobWsManager()


@router.websocket("/ws/jobs/{job_id}")
async def ws_job_updates(websocket: WebSocket, job_id: str) -> None:
    await ws_manager.connect(job_id, websocket)
    try:
        job = await job_storage.get(job_id)
        if job:
            await websocket.send_json(
                {
                    "job_id": job.id,
                    "status": job.status,
                    "step": job.step,
                    "progress": job.progress,
                    "message": "connected",
                }
            )

        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        await ws_manager.disconnect(job_id, websocket)

