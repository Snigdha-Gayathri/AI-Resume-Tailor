"""AI provider package.

Implements a modular provider architecture supporting OpenAI, Anthropic
Claude, Google Gemini, Ollama (local), and a deterministic Mock provider
used when no API key is configured.
"""
from app.ai.provider import AIProvider, get_provider

__all__ = ["AIProvider", "get_provider"]
