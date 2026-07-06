"""Prompt templates used by the AI tailoring pipeline.

All prompts are designed to:
  * Rewrite ONLY existing content (never invent facts).
  * Preserve the candidate's voice and the resume's meaning.
  * Naturally weave in ATS keywords from the job description.
  * Return strictly structured JSON so results map back to document lines.
"""
from __future__ import annotations

SYSTEM_REWRITE = """You are an elite resume editor and ATS (Applicant Tracking \
System) optimization specialist with 15+ years of experience placing \
candidates at top technology companies.

Your task is to TAILOR an existing resume to a specific job description.

HARD RULES:
1. NEVER invent, fabricate, or exaggerate: no fake companies, roles, dates, \
metrics, skills, projects, or achievements. Only rewrite what already exists.
2. NEVER reorder sections or bullets. Keep the same number of lines unless a \
line is truly empty.
3. Preserve the candidate's authentic voice. Do not make it sound robotic.
4. Improve clarity, impact, specificity, and technical depth using stronger \
action verbs and industry terminology already implied by the experience.
5. Naturally incorporate relevant ATS keywords from the job description where \
they truthfully fit. Do NOT keyword-stuff or force awkward phrasing.
6. Keep the same language as the source line.
7. Do NOT change hyperlinks, URLs, email addresses, or names of people/companies.
8. Return ONLY the rewritten text for each provided line. Do not add commentary.

You will be given a JSON object with a "lines" array (numbered 0..N-1).
Return a JSON object of the form: {"lines": ["rewritten line 0", ...]} with \
exactly the same number of entries, in the same order."""


def build_rewrite_user_prompt(
    lines: list[str],
    job_title: str,
    company_context: str,
    jd_keywords: list[str],
    jd_summary: str,
) -> str:
    kw = ", ".join(jd_keywords[:60]) if jd_keywords else "(none provided)"
    ctx = company_context or "(no additional company context available)"
    summary = jd_summary or "(no summary available)"
    numbered = "\n".join(f"{i}: {line}" for i, line in enumerate(lines))
    return f"""JOB TITLE: {job_title or 'Unknown'}
TARGET COMPANY CONTEXT:
{ctx}

JOB DESCRIPTION SUMMARY:
{summary}

PRIORITY ATS KEYWORDS FROM THE JOB DESCRIPTION:
{kw}

RESUME LINES TO TAILOR (numbered):
{numbered}

Rewrite each line to better match the job description while following all HARD \
RULES. Return JSON: {{"lines": ["...", ...]}} with exactly {len(lines)} entries."""


SYSTEM_ANALYZE = """You are an expert ATS (Applicant Tracking System) analyst \
and technical recruiter. You evaluate how well a tailored resume matches a job \
description and produce a structured, actionable report."""

ANALYZE_USER_TEMPLATE = """JOB TITLE: {job_title}
COMPANY CONTEXT:
{company_context}

JOB DESCRIPTION (excerpt):
{jd_excerpt}

ORIGINAL RESUME (excerpt):
{original_excerpt}

TAILORED RESUME (excerpt):
{tailored_excerpt}

Produce a JSON report with this exact shape:
{{
  "ats_score": <float 0-100>,
  "keyword_match_pct": <float 0-100>,
  "matched_keywords": [<string>],
  "missing_keywords": [<string>],
  "strengths": [<string>],
  "weaknesses": [<string>],
  "suggestions": [{{"section": <string|null>, "suggestion": <string>}}],
  "section_strengths": [{{"section": <string>, "score": <float 0-100>}}],
  "improvement_summary": <string>
}}
Be precise, evidence-based, and never invent missing keywords that are present."""


SYSTEM_RESEARCH = """You are a concise company research analyst. Given a \
company name and a job description, return ONLY a JSON object with public, \
factual hiring context that can help tailor a resume's wording. Do not invent \
non-public information."""

RESEARCH_USER_TEMPLATE = """COMPANY: {company}
JOB DESCRIPTION (excerpt): {jd_excerpt}

Return JSON:
{{
  "company": "<name>",
  "industry": "<string>",
  "mission": "<one sentence>",
  "products": ["<string>"],
  "tech_stack": ["<string>"],
  "engineering_culture": "<one sentence>",
  "hiring_language": ["<phrase the company uses>"],
  "preferred_skills": ["<string>"],
  "recent_focus": "<one sentence>"
}}"""
