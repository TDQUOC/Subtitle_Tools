from __future__ import annotations

from .models import Job, JobWsMessage
from .storage import job_storage
from .ws import ws_manager


async def save_and_publish(job: Job, message: str) -> None:
    job.touch()
    await job_storage.upsert(job)
    ws_msg = JobWsMessage(
        job_id=job.id,
        status=job.status,
        step=job.step,
        progress=job.progress,
        message=message,
    )
    await ws_manager.broadcast(job.id, ws_msg.model_dump(mode="json"))

