"""Document conversion and rendering utilities.

Uses LibreOffice (if installed) to render DOCX to PDF for preview/export, and
PyMuPDF to rasterize PDF pages to PNG for the in-app preview. All functions
degrade gracefully: if LibreOffice is unavailable, callers fall back to the
native format and the UI shows a text-based preview.
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import tempfile

import fitz

from app.config import get_settings
from app.logging_config import get_logger

logger = get_logger("utils.convert")


def _libreoffice_bin() -> str:
    return get_settings().LIBREOFFICE_BIN


def convert_docx_to_pdf(docx_bytes: bytes) -> bytes | None:
    """Convert DOCX bytes to PDF bytes using LibreOffice headless.

    Returns None if LibreOffice is not available or conversion fails.
    """
    bin_name = _libreoffice_bin()
    if not shutil.which(bin_name) and not os.path.exists(bin_name):
        logger.info("LibreOffice not found; skipping DOCX->PDF conversion.")
        return None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "input.docx")
            with open(src, "wb") as f:
                f.write(docx_bytes)
            subprocess.run(
                [
                    bin_name,
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    tmp,
                    src,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=120,
            )
            out = os.path.join(tmp, "input.pdf")
            if os.path.exists(out):
                with open(out, "rb") as f:
                    return f.read()
    except Exception as exc:  # pragma: no cover
        logger.warning("DOCX->PDF conversion failed: %s", exc)
    return None


def render_pdf_pages(pdf_bytes: bytes, dpi: int = 110) -> list[bytes]:
    """Render each PDF page to a PNG and return the raw image bytes."""
    images: list[bytes] = []
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            pix = page.get_pixmap(dpi=dpi)
            buf = io.BytesIO()
            buf.write(pix.tobytes("png"))
            images.append(buf.getvalue())
        doc.close()
    except Exception as exc:  # pragma: no cover
        logger.warning("PDF render failed: %s", exc)
    return images
