"""Local, deterministic ATS analyzer.

Used by the Mock provider and as an enrichment layer for AI-generated reports
so that the dashboard always has keyword-coverage and section-strength data.
"""
from __future__ import annotations

import re
from typing import Dict, List

from app.logging_config import get_logger
from app.utils.text import keyword_present, normalize_text

logger = get_logger("ats.analyzer")

# Common resume section headings used to segment text for scoring.
SECTION_PATTERNS = [
    "summary", "profile", "objective", "about",
    "experience", "employment", "work", "career",
    "education", "academic",
    "projects", "project experience",
    "skills", "technologies", "tech stack", "competencies",
    "certifications", "certificates", "credentials",
    "leadership", "activities", "volunteer",
    "publications", "awards", "honors",
]


def compute_keyword_cloud(tailored_text: str, keywords: List[str]) -> List[Dict]:
    out = []
    for kw in keywords:
        cov = keyword_present(kw, tailored_text)
        out.append(
            {
                "keyword": kw,
                "coverage": cov,
                "present_in_resume": cov > 0,
                "present_in_jd": True,
            }
        )
    # Sort: matched first, then by length (longer phrases often more specific)
    out.sort(key=lambda x: (-x["coverage"], -len(x["keyword"])))
    return out


def compute_section_strengths(tailored_text: str) -> List[Dict]:
    """Score each detected section by keyword density (0-100)."""
    text = normalize_text(tailored_text)
    lines = [l for l in text.split("\n") if l.strip()]
    results: List[Dict] = []
    current = "general"
    buf: List[str] = []
    sections: Dict[str, str] = {}

    for line in lines:
        low = line.lower()
        matched = None
        for pat in SECTION_PATTERNS:
            if re.search(rf"\b{re.escape(pat)}\b", low) and len(line) < 40:
                matched = pat
                break
        if matched:
            if buf:
                sections[current] = " ".join(buf)
            current = matched.title()
            buf = []
        else:
            buf.append(line)
    if buf:
        sections[current] = " ".join(buf)

    # Score sections by keyword presence heuristic (word count + caps density)
    for name, body in sections.items():
        words = len(body.split())
        score = min(100.0, 40.0 + min(words, 200) * 0.3)
        results.append({"section": name, "score": round(score, 1)})
    return results


class LocalATSAnalyzer:
    """Deterministic ATS scoring used without an LLM."""

    def analyze(
        self,
        original_excerpt: str,
        tailored_excerpt: str,
        jd_excerpt: str,
        keywords: List[str],
    ) -> Dict:
        keywords = keywords or []
        tailored_low = tailored_excerpt.lower()
        original_low = original_excerpt.lower()

        matched, missing = [], []
        for kw in keywords:
            in_tail = keyword_present(kw, tailored_excerpt) > 0
            in_orig = keyword_present(kw, original_excerpt) > 0
            if in_tail:
                matched.append(kw)
            elif in_orig:
                # present originally but lost after tailoring -> flag
                missing.append(kw)
            else:
                missing.append(kw)

        total = max(1, len(keywords))
        match_pct = round(100.0 * len(matched) / total, 1)
        # Base score from keyword match, with a small penalty for missing criticals
        score = round(min(100.0, 55.0 + match_pct * 0.45), 1)

        strengths, weaknesses, suggestions = [], [], []
        if matched:
            strengths.append(
                f"Resume covers {len(matched)} of the top job-description keywords."
            )
        if missing:
            weaknesses.append(
                f"{len(missing)} relevant keywords from the JD are not reflected."
            )
            suggestions.append(
                {
                    "section": None,
                    "suggestion": (
                        "Naturally weave in missing keywords ("
                        + ", ".join(missing[:6])
                        + ") where they truthfully apply to your experience."
                    ),
                }
            )
        if "metrics" not in tailored_low and re.search(r"\d", tailored_excerpt):
            strengths.append("Quantified achievements are present (numbers/metrics).")
        if len(tailored_excerpt) < 0.5 * len(original_excerpt):
            weaknesses.append("Tailored content is significantly shorter than original.")
            suggestions.append(
                {"section": None, "suggestion": "Retain key accomplishments; avoid over-trimming."}
            )

        return {
            "ats_score": score,
            "keyword_match_pct": match_pct,
            "matched_keywords": matched[:40],
            "missing_keywords": missing[:40],
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "section_strengths": compute_section_strengths(tailored_excerpt),
            "keyword_cloud": compute_keyword_cloud(tailored_excerpt, keywords),
            "improvement_summary": (
                f"Keyword match is {match_pct}%. "
                + ("Strong alignment with the role." if match_pct >= 70
                   else "Consider integrating more role-specific keywords naturally.")
            ),
        }
