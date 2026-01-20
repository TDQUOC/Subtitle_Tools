from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Dict, Optional

import aiofiles

from .config import settings
from .models import Job


class JobStorage:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = asyncio.Lock()
        self._jobs: Dict[str, Job] = {}

    async def load(self) -> None:
        async with self._lock:
            if not self._path.exists():
                self._jobs = {}
                return

            async with aiofiles.open(self._path, "r", encoding="utf-8") as f:
                raw = await f.read()

            if not raw.strip():
                self._jobs = {}
                return

            data = json.loads(raw)
            jobs: Dict[str, Job] = {}
            for job_id, job_dict in (data or {}).items():
                try:
                    jobs[job_id] = Job.model_validate(job_dict)
                except Exception:
                    continue

            self._jobs = jobs

    async def get(self, job_id: str) -> Optional[Job]:
        async with self._lock:
            job = self._jobs.get(job_id)
            return job.model_copy(deep=True) if job else None

    async def upsert(self, job: Job) -> None:
        async with self._lock:
            self._jobs[job.id] = job.model_copy(deep=True)
            await self._persist_locked()

    async def _persist_locked(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)

        payload = {job_id: job.model_dump(mode="json") for job_id, job in self._jobs.items()}
        tmp_path = self._path.with_suffix(self._path.suffix + ".tmp")

        async with aiofiles.open(tmp_path, "w", encoding="utf-8") as f:
            await f.write(json.dumps(payload, ensure_ascii=False, indent=2))

        os.replace(str(tmp_path), str(self._path))


job_storage = JobStorage(settings.jobs_path)

