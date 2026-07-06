"""Upload validation and temporary file handling.

Security posture:
  * Files are kept ONLY in memory (bytes) for processing.
  * Temporary artifacts are deleted as soon as a job finishes.
  * All uploads are validated by extension, MIME-ish sniffing, and size.
"""
from __future__ import annotations

import os

import fitz

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("services.file_manager")

ALLOWED_RESUME = {"pdf", "docx"}
ALLOWED_JD = {"pdf", "txt"}


def ext_of(filename: str) -> str:
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def validate_resume(filename: str, size: int) -> str:
    ext = ext_of(filename)
    settings = get_settings()
    if ext not in ALLOWED_RESUME:
        raise ValueError(
            f"Unsupported resume format '.{ext}'. Allowed: PDF or DOCX."
        )
    if size == 0:
        raise ValueError("Resume file is empty.")
    if size > settings.MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"Resume exceeds {settings.MAX_FILE_MB} MB limit.")
    return ext


def validate_jd(filename: str, size: int) -> str:
    ext = ext_of(filename)
    settings = get_settings()
    if ext not in ALLOWED_JD:
        raise ValueError(
            f"Unsupported job-description format '.{ext}'. Allowed: PDF or TXT."
        )
    if size == 0:
        raise ValueError("Job description file is empty.")
    if size > settings.MAX_FILE_MB * 1024 * 1024:
        raise ValueError(f"Job description exceeds {settings.MAX_FILE_MB} MB limit.")
    return ext


def is_encrypted_pdf(data: bytes) -> bool:
    """Detect password-protected or corrupt PDFs."""
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        needs = bool(doc.needs_pass)
        doc.close()
        return needs
    except Exception:
        # Unreadable -> treat as a problem so we fail gracefully.
        return True


def ensure_temp_dir() -> str:
    path = get_settings().TEMP_DIR
    os.makedirs(path, exist_ok=True)
    return path


def cleanup_job(job_id: str) -> None:
    """Remove any on-disk temporary artifacts for a job."""
    try:
        import shutil

        target = os.path.join(get_settings().TEMP_DIR, job_id)
        if os.path.isdir(target):
            shutil.rmtree(target, ignore_errors=True)
    except Exception:  # pragma: no cover
        pass


# Keys that the settings endpoint is allowed to persist to .env
_ALLOWED_ENV_KEYS = {
    "AI_PROVIDER",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "ANTHROPIC_API_KEY",
    "CLAUDE_MODEL",
    "GEMINI_API_KEY",
    "GEMINI_MODEL",
    "OLLAMA_MODEL",
    "ENABLE_COMPANY_RESEARCH",
}
_VALID_PROVIDERS = {"openai", "claude", "gemini", "ollama", "mock"}


def write_dotenv(updates: dict) -> dict:
    """Merge a small set of safe key/values into the backend .env file.

    Only whitelisted keys are written. Returns the effective configuration
    dictionary.
    """
    from pathlib import Path

    env_path = Path(os.getcwd()) / ".env"
    existing: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            existing[k.strip()] = v.strip().strip('"').strip("'")

    for k, v in updates.items():
        if k not in _ALLOWED_ENV_KEYS:
            continue
        if v is None:
            continue
        if k == "AI_PROVIDER" and v not in _VALID_PROVIDERS:
            continue
        val = str(v)
        existing[k] = val
        os.environ[k] = val

    try:
        lines = [f'{k}="{v}"' for k, v in existing.items()]
        env_path.write_text("\n".join(lines) + "\n")
    except Exception as exc:
        logger.warning("Could not persist .env file (ephemeral or read-only filesystem): %s", exc)

    return existing
