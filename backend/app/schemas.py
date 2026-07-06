"""Pydantic schemas for API requests and responses."""
from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class ProcessingStage(str, Enum):
    QUEUED = "queued"
    READING_RESUME = "reading_resume"
    READING_JD = "reading_jd"
    ANALYZING_ATS = "analyzing_ats"
    RESEARCHING_COMPANY = "researching_company"
    OPTIMIZING_RESUME = "optimizing_resume"
    GENERATING_PDF = "generating_pdf"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessRequest(BaseModel):
    """Payload sent alongside the uploaded files (optional metadata)."""

    job_title_hint: Optional[str] = Field(
        None, description="Optional job title to focus tailoring."
    )
    company_hint: Optional[str] = Field(
        None, description="Optional company name for research."
    )
    preserve_links: bool = Field(
        True, description="Preserve all hyperlinks (non-negotiable default)."
    )


class ATSSuggestion(BaseModel):
    section: Optional[str] = None
    suggestion: str


class KeywordItem(BaseModel):
    keyword: str
    coverage: float = Field(..., description="0-1 coverage in tailored resume")
    present_in_resume: bool = False
    present_in_jd: bool = False


class SectionStrength(BaseModel):
    section: str
    score: float = Field(..., description="0-100")


class ATSReport(BaseModel):
    ats_score: float = Field(..., description="Overall ATS compatibility 0-100")
    keyword_match_pct: float = Field(..., description="0-100")
    missing_keywords: List[str] = Field(default_factory=list)
    matched_keywords: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    suggestions: List[ATSSuggestion] = Field(default_factory=list)
    section_strengths: List[SectionStrength] = Field(default_factory=list)
    keyword_cloud: List[KeywordItem] = Field(default_factory=list)
    improvement_summary: str = ""
    generated_by_ai: bool = False


class ProcessResponse(BaseModel):
    job_id: str


class PreviewLine(BaseModel):
    original: str
    tailored: str
    changed: bool = False


class JobStatusResponse(BaseModel):
    job_id: str
    status: ProcessingStage
    progress: float = Field(0.0, ge=0.0, le=1.0)
    stage_message: str = ""
    error: Optional[str] = None
    preview: List[PreviewLine] = Field(default_factory=list)
    ats_report: Optional[ATSReport] = None
    original_pages: int = 0
    tailored_pages: int = 0
    downloads: Dict[str, str] = Field(default_factory=dict)
    input_format: Optional[str] = None


class SettingsResponse(BaseModel):
    provider: str
    model: str
    company_research_enabled: bool
    presets: Dict[str, str] = Field(default_factory=dict)
