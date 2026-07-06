"""Anthropic Claude provider."""
from __future__ import annotations

import json
from typing import Any, Dict, List

import httpx

from app.ai.prompts import (
    ANALYZE_USER_TEMPLATE,
    SYSTEM_ANALYZE,
    SYSTEM_RESEARCH,
    RESEARCH_USER_TEMPLATE,
    SYSTEM_REWRITE,
    build_rewrite_user_prompt,
)
from app.ai.provider import AIProvider
from app.config import Settings
from app.logging_config import get_logger

logger = get_logger("ai.claude")

CLAUDE_URL = "https://api.anthropic.com/v1/messages"


class ClaudeProvider(AIProvider):
    name = "claude"

    def __init__(self, settings: Settings):
        super().__init__(settings)
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not set.")
        self.model = settings.CLAUDE_MODEL

    async def _chat(self, system: str, user: str) -> str:
        async with httpx.AsyncClient(timeout=180) as client:
            resp = await client.post(
                CLAUDE_URL,
                headers={
                    "x-api-key": self.settings.ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": self.model,
                    "max_tokens": 4096,
                    "temperature": 0.2,
                    "system": system,
                    "messages": [{"role": "user", "content": user}],
                },
            )
            resp.raise_for_status()
            data = resp.json()
        return data["content"][0]["text"]

    async def _rewrite_lines_impl(
        self, lines: List[str], context: Dict[str, Any]
    ) -> List[str]:
        user = build_rewrite_user_prompt(
            lines,
            context.get("job_title", ""),
            context.get("company_context", ""),
            context.get("jd_keywords", []),
            context.get("jd_summary", ""),
        )
        text = await self._chat(SYSTEM_REWRITE, user)
        parsed = self._extract_json(text)
        return self._coerce_lines(parsed, lines)

    async def _analyze_impl(
        self, original_excerpt, tailored_excerpt, jd_excerpt, context
    ) -> Dict[str, Any]:
        user = ANALYZE_USER_TEMPLATE.format(
            job_title=context.get("job_title", "Unknown"),
            company_context=context.get("company_context", ""),
            jd_excerpt=jd_excerpt,
            original_excerpt=original_excerpt,
            tailored_excerpt=tailored_excerpt,
        )
        text = await self._chat(SYSTEM_ANALYZE, user)
        return self._extract_json(text)

    async def research_company(self, company: str, jd_excerpt: str) -> Dict[str, Any]:
        try:
            user = RESEARCH_USER_TEMPLATE.format(
                company=company, jd_excerpt=jd_excerpt[:2000]
            )
            text = await self._chat(SYSTEM_RESEARCH, user)
            return self._extract_json(text)
        except Exception as exc:  # pragma: no cover
            logger.warning("Company research failed: %s", exc)
            return {}
