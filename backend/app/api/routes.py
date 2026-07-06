"""FastAPI routes for the ResumeTailor AI backend."""
from __future__ import annotations

import os
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app.ats.report_pdf import build_ats_pdf
from app.config import get_settings
from app.logging_config import get_logger
from app.schemas import (
    ATSReport,
    JobStatusResponse,
    PreviewLine,
    ProcessResponse,
    ProcessingStage,
    SettingsResponse,
)
from app.services.file_manager import (
    cleanup_job,
    validate_jd,
    validate_resume,
    write_dotenv,
)
from pydantic import BaseModel
from app.services.job_store import create_job, get_job
from app.services.pipeline import run_pipeline

logger = get_logger("api.routes")
router = APIRouter(prefix="/api", tags=["resume"])


def _media_for(kind: str) -> str:
    if kind == "pdf":
        return "application/pdf"
    if kind == "docx":
        return (
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        )
    return "application/octet-stream"


@router.get("/health")
@router.get("/healthz")
def health():
    return {"status": "ok", "provider": get_settings().AI_PROVIDER}


@router.get("/settings", response_model=SettingsResponse)
def settings():
    s = get_settings()
    presets = {
        "openai": s.OPENAI_MODEL,
        "claude": s.CLAUDE_MODEL,
        "gemini": s.GEMINI_MODEL,
        "ollama": s.OLLAMA_MODEL,
    }
    return SettingsResponse(
        provider=s.AI_PROVIDER,
        model=presets.get(s.AI_PROVIDER, ""),
        company_research_enabled=s.ENABLE_COMPANY_RESEARCH,
        presets=presets,
    )


class SettingsUpdate(BaseModel):
    provider: Optional[str] = None
    model: Optional[str] = None
    api_key: Optional[str] = None
    company_research_enabled: Optional[bool] = None


_MODEL_KEY = {
    "openai": "OPENAI_MODEL",
    "claude": "CLAUDE_MODEL",
    "gemini": "GEMINI_MODEL",
    "ollama": "OLLAMA_MODEL",
}
_KEY_KEY = {
    "openai": "OPENAI_API_KEY",
    "claude": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY",
}


@router.put("/settings", response_model=SettingsResponse)
def update_settings(payload: SettingsUpdate):
    """Persist a small, safe subset of settings to the backend .env file."""
    updates: dict = {}
    if payload.provider is not None:
        updates["AI_PROVIDER"] = payload.provider
    provider = payload.provider or get_settings().AI_PROVIDER
    if payload.model is not None and provider in _MODEL_KEY:
        updates[_MODEL_KEY[provider]] = payload.model
    if payload.api_key is not None and provider in _KEY_KEY:
        updates[_KEY_KEY[provider]] = payload.api_key
    if payload.company_research_enabled is not None:
        updates["ENABLE_COMPANY_RESEARCH"] = (
            "true" if payload.company_research_enabled else "false"
        )

    effective = write_dotenv(updates)
    get_settings.cache_clear()
    prov = effective.get("AI_PROVIDER", "mock")
    presets = {
        "openai": effective.get("OPENAI_MODEL", ""),
        "claude": effective.get("CLAUDE_MODEL", ""),
        "gemini": effective.get("GEMINI_MODEL", ""),
        "ollama": effective.get("OLLAMA_MODEL", ""),
    }
    return SettingsResponse(
        provider=prov,
        model=presets.get(prov, ""),
        company_research_enabled=str(
            effective.get("ENABLE_COMPANY_RESEARCH", "false")
        ).lower()
        == "true",
        presets=presets,
    )


@router.post("/process", response_model=ProcessResponse)
async def process_resume(
    background: BackgroundTasks,
    resume: UploadFile = File(..., description="Resume PDF or DOCX"),
    jd: Optional[UploadFile] = File(None, description="Job description PDF or TXT"),
    job_title_hint: str = Form(""),
    company_hint: str = Form(""),
):
    # Read & validate resume
    resume_bytes = await resume.read()
    try:
        resume_ext = validate_resume(resume.filename or "resume.pdf", len(resume_bytes))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    jd_bytes = b""
    jd_name = "job_description.txt"
    if jd is not None and jd.filename:
        jd_bytes = await jd.read()
        try:
            jd_ext = validate_jd(jd.filename, len(jd_bytes))
            jd_name = f"job_description.{jd_ext}"
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
    else:
        # Allow raw pasted JD via form field fallback is handled on frontend.
        pass

    rec = create_job()
    meta = {
        "job_title_hint": job_title_hint.strip(),
        "company_hint": company_hint.strip(),
    }
    background.add_task(
        run_pipeline,
        rec.job_id,
        resume_bytes,
        f"resume.{resume_ext}",
        jd_bytes,
        jd_name,
        meta,
    )
    logger.info("Started job %s (format=%s, has_jd=%s)", rec.job_id, resume_ext, bool(jd_bytes))
    return ProcessResponse(job_id=rec.job_id)


def _build_status(rec) -> JobStatusResponse:
    downloads = {
        fmt: f"/api/download/{rec.job_id}/{fmt}" for fmt in rec.outputs
    }
    if rec.ats_report:
        downloads["ats"] = f"/api/download/{rec.job_id}/ats"
    ats = ATSReport(**rec.ats_report) if rec.ats_report else None
    return JobStatusResponse(
        job_id=rec.job_id,
        status=rec.status,
        progress=rec.progress,
        stage_message=rec.stage_message,
        error=rec.error,
        preview=rec.preview,
        ats_report=ats,
        original_pages=rec.original_pages,
        tailored_pages=rec.tailored_pages,
        downloads=downloads,
        input_format=rec.input_format,
    )


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def job_status(job_id: str):
    rec = get_job(job_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Job not found")
    return _build_status(rec)


@router.get("/preview/{job_id}/{side}/{page}")
def preview_image(job_id: str, side: str, page: int):
    rec = get_job(job_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Job not found")
    if side not in ("original", "tailored"):
        raise HTTPException(status_code=400, detail="side must be original|tailored")
    images = rec.original_preview if side == "original" else rec.tailored_preview
    idx = int(page)
    if idx < 0 or idx >= len(images):
        raise HTTPException(status_code=404, detail="Preview page not available")
    return Response(content=images[idx], media_type="image/png")


@router.get("/download/{job_id}/{kind}")
def download(job_id: str, kind: str):
    rec = get_job(job_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Job not found")
    if kind == "ats":
        if not rec.ats_report:
            raise HTTPException(status_code=404, detail="No report available")
        pdf = build_ats_pdf(rec.ats_report)
        return Response(
            content=pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=ats_report.pdf"},
        )
    data = rec.outputs.get(kind)
    if not data:
        raise HTTPException(status_code=404, detail=f"No '{kind}' output available")
    filename = f"tailored_resume.{kind}"
    return Response(
        content=data,
        media_type=_media_for(kind),
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
