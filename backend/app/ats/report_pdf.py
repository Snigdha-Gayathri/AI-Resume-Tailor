"""Generate a downloadable ATS report PDF using ReportLab."""
from __future__ import annotations

import io
from typing import Dict

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

ACCENT = colors.HexColor("#1E90FF")


def build_ats_pdf(report: Dict) -> bytes:
    """Render the ATS report dictionary into a PDF and return bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=LETTER,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        title="ResumeTailor AI - ATS Report",
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Title"], textColor=ACCENT, fontSize=22)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=colors.HexColor("#222"), fontSize=14)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10, leading=14)
    small = ParagraphStyle("small", parent=styles["BodyText"], fontSize=9, textColor=colors.HexColor("#555"))

    flow = []
    flow.append(Paragraph("ResumeTailor AI", h1))
    flow.append(Paragraph("ATS Compatibility Report", h2))
    flow.append(HRFlowable(width="100%", color=ACCENT, thickness=1.2, spaceAfter=10))

    score = report.get("ats_score", 0.0)
    match = report.get("keyword_match_pct", 0.0)
    flow.append(Paragraph(f"<b>Overall ATS Score:</b> {score:.0f} / 100", body))
    flow.append(Paragraph(f"<b>Keyword Match:</b> {match:.0f}%", body))
    flow.append(Spacer(1, 6))

    if report.get("improvement_summary"):
        flow.append(Paragraph(f"<b>Summary:</b> {report['improvement_summary']}", body))
        flow.append(Spacer(1, 8))

    def bullet_list(items, style=body):
        if not items:
            return Paragraph("<i>None</i>", small)
        return ListFlowable(
            [ListItem(Paragraph(str(i), style), leftIndent=8) for i in items],
            bulletType="bullet",
            start="•",
            leftIndent=12,
        )

    flow.append(Paragraph("Matched Keywords", h2))
    flow.append(bullet_list(report.get("matched_keywords", [])))
    flow.append(Spacer(1, 6))
    flow.append(Paragraph("Missing Keywords", h2))
    flow.append(bullet_list(report.get("missing_keywords", [])))
    flow.append(Spacer(1, 6))
    flow.append(Paragraph("Strengths", h2))
    flow.append(bullet_list(report.get("strengths", [])))
    flow.append(Spacer(1, 6))
    flow.append(Paragraph("Weaknesses", h2))
    flow.append(bullet_list(report.get("weaknesses", [])))
    flow.append(Spacer(1, 6))
    flow.append(Paragraph("Suggestions", h2))
    sugg = report.get("suggestions", [])
    flow.append(
        bullet_list([f"{s.get('section') + ': ' if s.get('section') else ''}{s.get('suggestion')}" for s in sugg])
    )

    flow.append(Spacer(1, 8))
    flow.append(Paragraph("Section Strength", h2))
    for sec in report.get("section_strengths", []):
        name = sec.get("section", "?")
        sc = sec.get("score", 0.0)
        flow.append(Paragraph(f"{name}: {sc:.0f}/100", small))

    doc.build(flow)
    return buf.getvalue()
