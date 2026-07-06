"""Resume tailoring pipeline orchestrator.

Runs the multi-stage flow:
  1. Parse resume (extract rewritable lines, preserve everything else)
  2. Parse job description (structured requirements + keywords)
  3. Company research (optional, when enabled)
  4. ATS analysis (keyword set)
  5. Resume optimization (AI rewrite of lines, 1:1 mapping)
  6. Keyword injection (handled inside the AI rewrite prompt)
  7. ATS score + dashboard data
  8. Generate tailored document (PDF/DOCX) with hyperlinks intact
"""
from __future__ import annotations

import fitz

from app.ai.provider import get_provider
from app.ats.analyzer import compute_keyword_cloud, compute_section_strengths
from app.config import get_settings
from app.document_engine.base import get_engine
from app.logging_config import get_logger
from app.parsers.jd_parser import parse_jd
from app.parsers.txt_parser import read_txt
from app.schemas import PreviewLine, ProcessingStage
from app.services.file_manager import cleanup_job, ext_of, is_encrypted_pdf
from app.services.job_store import JobRecord, get_job, stage
from app.utils.convert import convert_docx_to_pdf, render_pdf_pages

logger = get_logger("services.pipeline")


def _read_jd(data: bytes, filename: str) -> str:
    ext = ext_of(filename)
    if ext == "txt":
        return read_txt(data)
    if ext == "pdf":
        doc = fitz.open(stream=data, filetype="pdf")
        text = "\n".join(p.get_text("text") for p in doc)
        doc.close()
        return text
    raise ValueError(f"Unsupported JD format: {ext}")


def _format_company(info: dict) -> str:
    if not info:
        return ""
    parts = []
    for key in ("industry", "mission", "engineering_culture", "recent_focus"):
        if info.get(key):
            parts.append(f"{key.replace('_', ' ').title()}: {info[key]}")
    if info.get("tech_stack"):
        parts.append("Tech stack: " + ", ".join(info["tech_stack"][:12]))
    if info.get("preferred_skills"):
        parts.append("Preferred skills: " + ", ".join(info["preferred_skills"][:12]))
    if info.get("hiring_language"):
        parts.append("Hiring language: " + ", ".join(info["hiring_language"][:10]))
    return "\n".join(parts)


def _enrich_report(report: dict, tailored_text: str, keywords: list[str]) -> dict:
    """Guarantee dashboard fields exist by computing them locally."""
    report.setdefault("keyword_cloud", compute_keyword_cloud(tailored_text, keywords))
    report.setdefault("section_strengths", compute_section_strengths(tailored_text))
    report.setdefault("matched_keywords", [])
    report.setdefault("missing_keywords", [])
    report.setdefault("strengths", [])
    report.setdefault("weaknesses", [])
    report.setdefault("suggestions", [])
    report.setdefault(
        "improvement_summary",
        f"Keyword match: {report.get('keyword_match_pct', 0)}%.",
    )
    # Ensure ats_score / keyword_match_pct present
    report.setdefault("ats_score", 0.0)
    report.setdefault("keyword_match_pct", 0.0)
    return report


def _make_preview(fmt: str, data: bytes) -> list[bytes]:
    if fmt == "pdf":
        return render_pdf_pages(data)
    # DOCX -> PDF (LibreOffice) -> images; empty if unavailable.
    pdf = convert_docx_to_pdf(data)
    if pdf:
        return render_pdf_pages(pdf)
    return []


async def run_pipeline(
    job_id: str,
    resume_bytes: bytes,
    resume_name: str,
    jd_bytes: bytes,
    jd_name: str,
    meta: dict,
) -> None:
    rec: JobRecord = get_job(job_id)
    settings = get_settings()
    provider = get_provider(settings)
    try:
        stage(rec, ProcessingStage.READING_RESUME, "Reading resume...")
        fmt = ext_of(resume_name)
        if fmt == "pdf" and is_encrypted_pdf(resume_bytes):
            raise ValueError(
                "The resume PDF is password-protected or corrupted and cannot be processed."
            )
        engine = get_engine(fmt, resume_bytes)
        original_lines = engine.extract_lines()
        rec.input_format = fmt
        logger.info("Extracted %d rewritable lines from %s", len(original_lines), fmt)

        stage(rec, ProcessingStage.READING_JD, "Reading job description...")
        jd_text = _read_jd(jd_bytes, jd_name)
        jd_data = parse_jd(jd_text, provider)

        stage(rec, ProcessingStage.ANALYZING_ATS, "Analyzing ATS keywords...")
        company_ctx = ""
        if (
            settings.ENABLE_COMPANY_RESEARCH
            and meta.get("company_hint")
            and provider.name != "mock"
        ):
            stage(rec, ProcessingStage.RESEARCHING_COMPANY, "Researching company...")
            info = await provider.research_company(meta["company_hint"], jd_text)
            company_ctx = _format_company(info)

        stage(rec, ProcessingStage.OPTIMIZING_RESUME, "Optimizing resume content...")
        context = {
            "job_title": meta.get("job_title_hint") or jd_data.job_title or "Unknown",
            "company_context": company_ctx,
            "jd_keywords": jd_data.keywords,
            "jd_summary": jd_data.summary,
        }
        tailored = await provider.rewrite_lines(original_lines, context)
        if len(tailored) != len(original_lines):
            logger.warning("Line count drift; truncating/padding to original length.")
            tailored = (list(tailored) + list(original_lines))[: len(original_lines)]
        engine.apply_lines(tailored)
        doc_pages = engine.page_count  # capture before save() may close the doc

        stage(rec, ProcessingStage.GENERATING_PDF, "Generating tailored document...")
        outputs: dict[str, bytes] = {}
        primary = engine.save(fmt)
        outputs[fmt] = primary
        if "pdf" in engine.supported_outputs() and fmt != "pdf":
            pdf_out = engine.save("pdf")
            if pdf_out:
                outputs["pdf"] = pdf_out

        tailored_text = "\n".join(tailored)
        original_text = "\n".join(original_lines)

        report = await provider.analyze_ats(
            original_text[:4000], tailored_text[:4000], jd_text[:4000], context
        )
        report = _enrich_report(report, tailored_text, jd_data.keywords)
        rec.ats_report = report

        rec.preview = [
            PreviewLine(original=o, tailored=t, changed=o.strip() != t.strip())
            for o, t in zip(original_lines, tailored)
        ]

        rec.original_preview = _make_preview(fmt, resume_bytes)
        if "pdf" in outputs:
            rec.tailored_preview = _make_preview("pdf", outputs["pdf"])
        elif fmt == "docx" and "docx" in outputs:
            rec.tailored_preview = _make_preview("docx", outputs["docx"])
        rec.original_pages = max(len(rec.original_preview), doc_pages)
        rec.tailored_pages = max(len(rec.tailored_preview), doc_pages)

        rec.outputs = outputs
        stage(rec, ProcessingStage.COMPLETED, "Resume tailored successfully.")
        logger.info("Job %s completed.", job_id)
    except Exception as exc:  # pragma: no cover
        logger.exception("Pipeline failed for job %s", job_id)
        rec.error = str(exc)
        stage(rec, ProcessingStage.FAILED, f"Failed: {exc}")
    finally:
        cleanup_job(job_id)
