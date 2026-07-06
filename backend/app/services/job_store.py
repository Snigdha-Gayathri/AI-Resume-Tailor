"""In-memory job store.

Stores the live status of each processing job plus its generated artifacts.
Artifacts live only in memory for the lifetime of the process and are removed
when the job is garbage collected / the server restarts (acceptable: the user
downloads them immediately). Uploaded source files are never persisted.
"""
from __future__ import annotations

import threading
import time
import uuid
from typing import Dict, List, Optional

from app.schemas import ATSReport, PreviewLine, ProcessingStage

_lock = threading.Lock()
JOBS: Dict[str, "JobRecord"] = {}


class JobRecord:
    def __init__(self, job_id: str):
        self.job_id = job_id
        self.status: ProcessingStage = ProcessingStage.QUEUED
        self.progress: float = 0.0
        self.stage_message: str = "Queued"
        self.error: Optional[str] = None
        self.preview: List[PreviewLine] = []
        self.ats_report: Optional[dict] = None
        self.outputs: Dict[str, bytes] = {}  # format -> bytes
        self.original_preview: List[bytes] = []  # PNG bytes
        self.tailored_preview: List[bytes] = []
        self.original_pages: int = 0
        self.tailored_pages: int = 0
        self.input_format: Optional[str] = None
        self.created_at: float = time.time()


def create_job() -> JobRecord:
    job_id = uuid.uuid4().hex
    with _lock:
        rec = JobRecord(job_id)
        JOBS[job_id] = rec
    return rec


def get_job(job_id: str) -> Optional[JobRecord]:
    with _lock:
        return JOBS.get(job_id)


def set_stage(rec: JobRecord, stage: ProcessingStage, message: str, progress: float) -> None:
    with _lock:
        rec.status = stage
        rec.stage_message = message
        rec.progress = progress


_STAGE_ORDER = {
    ProcessingStage.QUEUED: 0.0,
    ProcessingStage.READING_RESUME: 0.12,
    ProcessingStage.READING_JD: 0.25,
    ProcessingStage.ANALYZING_ATS: 0.40,
    ProcessingStage.RESEARCHING_COMPANY: 0.52,
    ProcessingStage.OPTIMIZING_RESUME: 0.78,
    ProcessingStage.GENERATING_PDF: 0.92,
    ProcessingStage.COMPLETED: 1.0,
    ProcessingStage.FAILED: 1.0,
}


def stage(rec: JobRecord, stage: ProcessingStage, message: str) -> None:
    """Set stage using the canonical progress for that stage."""
    prog = _STAGE_ORDER.get(stage, rec.progress)
    set_stage(rec, stage, message, prog)
