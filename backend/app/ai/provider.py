"""Abstract AI provider interface and factory.

Each provider implements two core async methods:
  * rewrite_lines(lines, context) -> list[str]
  * analyze_ats(...) -> dict
and an optional research_company(...) -> dict.
"""
from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from app.config import Settings, get_settings
from app.logging_config import get_logger

logger = get_logger("ai.provider")


class AIProvider(ABC):
    """Base class for all AI providers."""

    name: str = "base"

    def __init__(self, settings: Settings):
        self.settings = settings

    # -------- High-level orchestration (shared) --------

    async def rewrite_lines(
        self, lines: List[str], context: Dict[str, Any]
    ) -> List[str]:
        """Rewrite resume lines. Must return a list of equal length."""
        if not lines:
            return []
        return await self._rewrite_lines_impl(lines, context)

    async def analyze_ats(
        self,
        original_excerpt: str,
        tailored_excerpt: str,
        jd_excerpt: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        return await self._analyze_impl(
            original_excerpt, tailored_excerpt, jd_excerpt, context
        )

    async def research_company(
        self, company: str, jd_excerpt: str
    ) -> Dict[str, Any]:
        # Default: no research available.
        return {}

    # -------- Provider-specific implementations --------

    @abstractmethod
    async def _rewrite_lines_impl(
        self, lines: List[str], context: Dict[str, Any]
    ) -> List[str]:
        ...

    @abstractmethod
    async def _analyze_impl(
        self,
        original_excerpt: str,
        tailored_excerpt: str,
        jd_excerpt: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        ...

    # -------- Shared JSON helpers --------

    @staticmethod
    def _extract_json(text: str) -> Dict[str, Any]:
        """Robustly extract a JSON object from an LLM response."""
        text = text.strip()
        # Strip code fences if present
        if text.startswith("```"):
            text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
            text = re.sub(r"\n?```$", "", text).strip()
        # Find the outermost braces
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:  # pragma: no cover
            logger.warning("Failed to parse JSON from model response: %s", exc)
            raise ValueError(f"Invalid JSON from model: {exc}") from exc

    @staticmethod
    def _coerce_lines(parsed: Dict[str, Any], original: List[str]) -> List[str]:
        lines = parsed.get("lines")
        if not isinstance(lines, list) or len(lines) != len(original):
            logger.warning(
                "Model returned %s lines, expected %s. Falling back.",
                len(lines) if isinstance(lines, list) else "non-list",
                len(original),
            )
            return list(original)
        return [str(x) for x in lines]


def get_provider(settings: Optional[Settings] = None) -> AIProvider:
    """Return the configured AI provider instance."""
    settings = settings or get_settings()
    provider = (settings.AI_PROVIDER or "mock").lower()
    if provider == "openai":
        from app.ai.openai_provider import OpenAIProvider

        return OpenAIProvider(settings)
    if provider == "claude":
        from app.ai.claude_provider import ClaudeProvider

        return ClaudeProvider(settings)
    if provider == "gemini":
        from app.ai.gemini_provider import GeminiProvider

        return GeminiProvider(settings)
    if provider == "ollama":
        from app.ai.ollama_provider import OllamaProvider

        return OllamaProvider(settings)
    from app.ai.mock_provider import MockProvider

    return MockProvider(settings)
