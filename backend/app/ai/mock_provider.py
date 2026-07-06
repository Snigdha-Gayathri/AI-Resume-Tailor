"""Deterministic Mock provider.

Used when AI_PROVIDER=mock (the default). It keeps the full pipeline
runnable without any API key: documents are preserved exactly, and the
ATS report is produced with local, deterministic heuristics. No external
calls are made.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from app.ai.provider import AIProvider
from app.config import Settings
from app.logging_config import get_logger

logger = get_logger("ai.mock")


class MockProvider(AIProvider):
    name = "mock"

    def __init__(self, settings: Settings):
        super().__init__(settings)

    async def _rewrite_lines_impl(
        self, lines: List[str], context: Dict[str, Any]
    ) -> List[str]:
        # No AI: return lines unchanged. The pipeline still works end-to-end
        # for testing document fidelity, hyperlink preservation, and export.
        return list(lines)

    async def _analyze_impl(
        self, original_excerpt, tailored_excerpt, jd_excerpt, context
    ) -> Dict[str, Any]:
        # Fallback to the local analyzer so a meaningful report is produced.
        from app.ats.analyzer import LocalATSAnalyzer

        keywords = context.get("jd_keywords", [])
        analyzer = LocalATSAnalyzer()
        return analyzer.analyze(
            original_excerpt, tailored_excerpt, jd_excerpt, keywords
        )

    async def research_company(self, company: str, jd_excerpt: str) -> Dict[str, Any]:
        return {}
