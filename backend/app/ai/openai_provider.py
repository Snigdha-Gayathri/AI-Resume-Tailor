"""OpenAI chat provider."""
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

logger = get_logger("ai.openai")

OPENAI_URL = "https://api.openai.com/v1/chat/completions"


class OpenAIProvider(AIProvider):
    name = "openai"

    def __init__(self, settings: Settings):
        super().__init__(settings)
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set.")
        self.model = settings.OPENAI_MODEL

    async def _chat(self, system: str, user: str, use_json: bool = True) -> str:
        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if use_json:
            payload["response_format"] = {"type": "json_object"}
        async with httpx.AsyncClient(timeout=180) as client:
            resp = await client.post(
                OPENAI_URL,
                headers={
                    "Authorization": f"Bearer {self.settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
        return data["choices"][0]["message"]["content"]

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
        text = await self._chat(SYSTEM_REWRITE, user, use_json=True)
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
        text = await self._chat(SYSTEM_ANALYZE, user, use_json=True)
        return self._extract_json(text)

    async def research_company(self, company: str, jd_excerpt: str) -> Dict[str, Any]:
        try:
            user = RESEARCH_USER_TEMPLATE.format(
                company=company, jd_excerpt=jd_excerpt[:2000]
            )
            text = await self._chat(SYSTEM_RESEARCH, user, use_json=True)
            return self._extract_json(text)
        except Exception as exc:  # pragma: no cover
            logger.warning("Company research failed: %s", exc)
            return {}
