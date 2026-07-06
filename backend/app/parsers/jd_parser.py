"""Job Description parser.

Produces a structured :class:`JDData` object used across the pipeline:
  * Stage 2 (parse JD) -> structured requirements
  * Stage 6 (keyword injection) -> ATS keyword list
  * Stage 7 (ATS score) -> coverage targets
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.ai.provider import AIProvider
from app.logging_config import get_logger
from app.utils.text import extract_keywords, normalize_text

logger = get_logger("parsers.jd")


@dataclass
class JDData:
    """Structured representation of a job description."""

    raw_text: str = ""
    summary: str = ""
    job_title: Optional[str] = None
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    soft_skills: List[str] = field(default_factory=list)
    technical_skills: List[str] = field(default_factory=list)
    responsibilities: List[str] = field(default_factory=list)
    qualifications: List[str] = field(default_factory=list)
    action_verbs: List[str] = field(default_factory=list)
    ats_keywords: List[str] = field(default_factory=list)
    technologies: List[str] = field(default_factory=list)
    industry_terms: List[str] = field(default_factory=list)
    repeated_phrases: List[str] = field(default_factory=list)
    hidden_signals: List[str] = field(default_factory=list)
    experience_expectations: Optional[str] = None

    @property
    def keywords(self) -> List[str]:
        """Flat, deduplicated keyword list for matching/coverage."""
        seen = set()
        out: List[str] = []
        for k in (
            self.ats_keywords
            + self.required_skills
            + self.technical_skills
            + self.preferred_skills
            + self.technologies
            + self.industry_terms
        ):
            kl = k.lower().strip()
            if kl and kl not in seen:
                seen.add(kl)
                out.append(kl)
        return out


def _local_parse(text: str) -> JDData:
    """Deterministic local parse (used by the mock provider)."""
    text = normalize_text(text)
    keywords = extract_keywords(text, max_keywords=90)

    # Detect a job title from the first line / common patterns
    job_title = None
    first_line = text.split("\n", 1)[0][:80]
    title_match = re.search(
        r"(senior|junior|staff|principal|lead|associate)?\s*(software|data|ml|machine learning|frontend|backend|full[ -]?stack|devops|cloud|product|engineering)\s+(engineer|developer|scientist|analyst|manager|architect)",
        text,
        re.IGNORECASE,
    )
    if title_match:
        job_title = title_match.group(0).strip().title()
    elif first_line:
        job_title = first_line

    # Split responsibilities / qualifications heuristically
    responsibilities, qualifications = [], []
    for line in re.split(r"[\n•\-\*]", text):
        line = line.strip(" .-")
        low = line.lower()
        if not line:
            continue
        if any(w in low for w in ("bachelor", "degree", "years", "experience", "certified", "qualif")):
            qualifications.append(line[:120])
        elif any(w in low for w in ("responsible", "develop", "build", "design", "maintain", "collaborate", "own")):
            responsibilities.append(line[:120])

    # Action verbs (common resume/JD verbs)
    verbs = set()
    for v in re.findall(
        r"\b(led|built|designed|developed|implemented|architected|optimized|"
        r"delivered|launched|scaled|automated|improved|drove|managed|created|"
        r"mentored|spearheaded|reduced|increased|shipped|owned|partnered)\b",
        text,
        re.IGNORECASE,
    ):
        verbs.add(v.lower())

    summary = text[:600]

    return JDData(
        raw_text=text,
        summary=summary,
        job_title=job_title,
        ats_keywords=keywords,
        responsibilities=responsibilities[:30],
        qualifications=qualifications[:30],
        action_verbs=sorted(verbs),
        required_skills=keywords[:30],
        technical_skills=keywords[:30],
    )


_JD_SYSTEM = """You are a job-description analysis engine. Given a job \
description, extract a structured JSON object. Return ONLY JSON."""


_JD_USER = """Extract the following from this job description:
- job_title
- summary (<=120 words)
- required_skills (list)
- preferred_skills (list)
- soft_skills (list)
- technical_skills (list)
- responsibilities (list)
- qualifications (list)
- action_verbs (list)
- ats_keywords (list of the most important ATS keywords, <=40)
- technologies (list)
- industry_terms (list)
- repeated_phrases (list of phrases repeated in the JD)
- hidden_signals (list of implied expectations)
- experience_expectations (string, e.g. "5+ years")

JOB DESCRIPTION:
{jd}

Return JSON only."""


def parse_jd(text: str, provider: Optional[AIProvider] = None) -> JDData:
    """Parse a job description into structured data.

    Uses the AI provider when available; otherwise uses local heuristics.
    """
    text = normalize_text(text)
    if provider is not None and provider.name != "mock":
        try:
            import asyncio

            raw = asyncio.get_event_loop().run_until_complete(
                provider._chat(_JD_SYSTEM, _JD_USER.format(jd=text[:6000]))
                if hasattr(provider, "_chat")
                else _local_parse(text)
            ) if False else None
            # Use provider's chat through analyze-style call is awkward;
            # instead call the provider's internal chat if present.
            chat = getattr(provider, "_chat", None)
            if chat is not None:
                resp = asyncio.run(chat(_JD_SYSTEM, _JD_USER.format(jd=text[:6000])))
                data = json.loads(_safe_json(resp))
                return _from_dict(data, text)
        except Exception as exc:  # pragma: no cover
            logger.warning("AI JD parse failed, using local: %s", exc)

    return _local_parse(text)


def _safe_json(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text).strip()
    s, e = text.find("{"), text.rfind("}")
    if s != -1 and e != -1:
        text = text[s : e + 1]
    return text


def _from_dict(data: Dict[str, Any], raw: str) -> JDData:
    def lst(key):
        v = data.get(key)
        return v if isinstance(v, list) else []

    return JDData(
        raw_text=raw,
        summary=(data.get("summary") or "")[:600],
        job_title=data.get("job_title"),
        required_skills=lst("required_skills"),
        preferred_skills=lst("preferred_skills"),
        soft_skills=lst("soft_skills"),
        technical_skills=lst("technical_skills"),
        responsibilities=lst("responsibilities"),
        qualifications=lst("qualifications"),
        action_verbs=lst("action_verbs"),
        ats_keywords=lst("ats_keywords") or extract_keywords(raw, 40),
        technologies=lst("technologies"),
        industry_terms=lst("industry_terms"),
        repeated_phrases=lst("repeated_phrases"),
        hidden_signals=lst("hidden_signals"),
        experience_expectations=data.get("experience_expectations"),
    )
