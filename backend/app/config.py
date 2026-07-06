"""Application configuration loaded from environment variables.

All settings are read from the environment (or a local `.env` file).
The active AI provider is chosen with `AI_PROVIDER`; only the API key
for the selected provider is required.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for ResumeTailor AI."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # ---- AI provider ----
    AI_PROVIDER: str = "mock"  # openai | claude | gemini | ollama | mock

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-3-5-sonnet-20241022"

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1"

    # ---- Optional company research ----
    ENABLE_COMPANY_RESEARCH: bool = False
    SEARCH_API_KEY: str = ""

    # ---- Server / processing ----
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    MAX_FILE_MB: int = 30
    MAX_PAGES: int = 20
    TEMP_DIR: str = "/tmp/resume_tailor"
    LIBREOFFICE_BIN: str = "libreoffice"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    LOG_LEVEL: str = "INFO"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def temp_path(self) -> str:
        return self.TEMP_DIR


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
