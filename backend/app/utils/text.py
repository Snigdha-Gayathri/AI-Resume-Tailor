"""Text utilities: normalization, tokenization, keyword extraction."""
from __future__ import annotations

import re
from typing import List, Set

# A curated list of common technical / professional skills used to seed
# keyword detection. The JD parser also extracts skill-like phrases directly
# from the job description, so this list is only a helper, not a hard filter.
KNOWN_SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "ruby", "rust", "swift", "kotlin", "scala", "php", "sql", "nosql",
    "react", "angular", "vue", "svelte", "node", "node.js", "express",
    "django", "flask", "fastapi", "spring", "spring boot", "rails", ".net",
    "aws", "azure", "gcp", "google cloud", "terraform", "kubernetes", "docker",
    "ansible", "jenkins", "ci/cd", "linux", "unix", "bash", "powershell",
    "machine learning", "deep learning", "nlp", "computer vision", "ai",
    "data science", "pandas", "numpy", "tensorflow", "pytorch", "sklearn",
    "spark", "hadoop", "kafka", "elasticsearch", "redis", "mongodb", "postgresql",
    "mysql", "oracle", "dynamodb", "graphql", "rest", "restful", "microservices",
    "agile", "scrum", "kanban", "jira", "confluence", "git", "github", "gitlab",
    "html", "css", "sass", "tailwind", "bootstrap", "webpack", "vite",
    "tableau", "power bi", "excel", "figma", "sketch", "photoshop",
    "leadership", "mentoring", "communication", "problem solving",
    "project management", "product management", "stakeholder", "cross-functional",
]

_STOPWORDS = {
    "the", "and", "for", "with", "you", "our", "are", "but", "not", "have",
    "has", "will", "your", "from", "this", "that", "into", "they", "their",
    "what", "when", "who", "how", "why", "can", "should", "must", "may",
    "able", "via", "per", "etc", "including", "such", "like", "well", "more",
    "most", "some", "all", "any", "each", "both", "than", "then", "them",
    "then", "now", "here", "there", "we", "us", "be", "to", "of", "in", "on",
    "at", "as", "by", "an", "a", "is", "it", "or", "if", "do", "so",
}


def normalize_text(text: str) -> str:
    """Normalize whitespace and casing for comparison."""
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def tokenize(text: str) -> List[str]:
    """Return lowercase word tokens."""
    return re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\.\+\#/]*", text.lower())


def looks_like_link(text: str) -> bool:
    """Heuristic: does this string look like a URL or email?"""
    t = text.strip().lower()
    if not t:
        return False
    return (
        "http://" in t
        or "https://" in t
        or "www." in t
        or re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", t) is not None
    )


def extract_keywords(text: str, max_keywords: int = 80) -> List[str]:
    """Extract likely ATS keywords from a block of text.

    Combines a curated skills list with phrases detected in the text.
    """
    lowered = text.lower()
    found: List[str] = []

    # 1) Curated skills present in the text (multi-word first)
    for skill in sorted(KNOWN_SKILLS, key=len, reverse=True):
        # Use word-boundary matching for single tokens, substring for phrases.
        if " " in skill or "/" in skill:
            if skill in lowered:
                found.append(skill)
        else:
            if re.search(rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])", lowered):
                found.append(skill)

    # 2) Capitalized phrase detection (e.g., "REST API", "Kafka Streams")
    for m in re.finditer(r"\b([A-Z][a-z0-9]+(?:\s+[A-Z][a-z0-9]+){1,3})\b", text):
        phrase = m.group(1).strip().lower()
        if phrase not in found and phrase not in _STOPWORDS:
            # Only keep if it looks like a tech/domain phrase
            if re.search(r"[A-Z]", m.group(1)):
                found.append(phrase)

    # 3) Frequent meaningful unigrams
    counts: dict[str, int] = {}
    for tok in tokenize(text):
        if tok in _STOPWORDS or len(tok) <= 2:
            continue
        counts[tok] = counts.get(tok, 0) + 1
    for tok, _ in sorted(counts.items(), key=lambda x: -x[1]):
        if tok not in found:
            found.append(tok)
        if len(found) >= max_keywords:
            break

    # Deduplicate preserving order
    seen: Set[str] = set()
    result: List[str] = []
    for k in found:
        if k not in seen:
            seen.add(k)
            result.append(k)
    return result[:max_keywords]


def keyword_present(keyword: str, text: str) -> float:
    """Return coverage 0..1 of a keyword in text (substring based)."""
    if not keyword:
        return 0.0
    kw = keyword.lower()
    low = text.lower()
    if " " in kw or "/" in kw:
        return 1.0 if kw in low else 0.0
    return 1.0 if re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", low) else 0.0
