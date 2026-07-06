"""DOCX document engine.

Uses python-docx to manipulate the document at the run/paragraph level so that
* every style, font, color, margin, table, bullet, header/footer and image is
  preserved,
* hyperlinks remain fully intact (their runs are never touched),
* only the textual content of rewritable runs is replaced.
"""
from __future__ import annotations

import io
from typing import List, Optional

from docx import Document
from docx.oxml.ns import qn

from app.document_engine.base import DocumentEngine
from app.document_engine.hyperlinks import is_rewritable_run
from app.logging_config import get_logger
from app.utils.text import looks_like_link

logger = get_logger("doc_engine.docx")


def _iter_paragraphs(doc: Document):
    """Yield all editable paragraphs in a stable, deterministic order.

    Order: body paragraphs -> table cell paragraphs -> header/footer paragraphs.
    This order is identical between extraction and rewriting.
    """
    for p in doc.paragraphs:
        yield p
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p
    for section in doc.sections:
        for part in (
            section.header,
            section.footer,
            section.first_page_header,
            section.first_page_footer,
            section.even_page_header,
            section.even_page_footer,
        ):
            if part is None:
                continue
            for p in part.paragraphs:
                yield p


def _is_heading_like(para, text: str) -> bool:
    """True for section titles / short ALL-CAPS labels we must not rewrite."""
    style = para.style.name if para.style else ""
    if style and style.lower().startswith("heading"):
        return True
    words = text.split()
    if 1 <= len(words) <= 3 and text == text.upper() and any(c.isalpha() for c in text):
        return True
    return False


def _rewritable_text(para) -> str:
    """Concatenate the text of rewritable runs (excluding hyperlinks/fields)."""
    return "".join(r.text for r in para.runs if is_rewritable_run(r))


def _set_paragraph_text(para, new_text: str) -> None:
    """Replace a paragraph's rewritable text, preserving the dominant style.

    The longest rewritable run keeps its run properties (font, size, color,
    bold/italic); the other rewritable runs are removed. Hyperlink and field
    runs are left completely untouched so links and page numbers survive.
    """
    rewritable = [r for r in para.runs if is_rewritable_run(r)]
    if not rewritable:
        return
    base = max(rewritable, key=lambda r: len(r.text))
    base.text = new_text
    for r in rewritable:
        if r is not base:
            r._r.getparent().remove(r._r)


class DocxEngine(DocumentEngine):
    """Engine for .docx resumes with full fidelity."""

    def __init__(self, data: bytes):
        super().__init__(data)
        self.doc = Document(io.BytesIO(data))
        self._lines: List[str] = []
        self._rewritable_flags: List[bool] = []
        self._build_index()

    def _build_index(self) -> None:
        self._lines = []
        self._rewritable_flags = []
        for para in _iter_paragraphs(self.doc):
            text = _rewritable_text(para).strip()
            if not text:
                self._rewritable_flags.append(False)
                continue
            if looks_like_link(text) or _is_heading_like(para, text):
                self._rewritable_flags.append(False)
                continue
            self._lines.append(text)
            self._rewritable_flags.append(True)

    def extract_lines(self) -> List[str]:
        return list(self._lines)

    def apply_lines(self, new_lines: List[str]) -> None:
        if len(new_lines) != len(self._lines):
            logger.warning(
                "Line count mismatch: got %d tailored lines for %d originals",
                len(new_lines),
                len(self._lines),
            )
        idx = 0
        for para, rewritable in zip(_iter_paragraphs(self.doc), self._rewritable_flags):
            if not rewritable:
                continue
            if idx >= len(new_lines):
                break
            _set_paragraph_text(para, new_lines[idx])
            idx += 1

    def save(self, output_format: str = "docx") -> bytes:
        if output_format.lower() == "pdf":
            # Use the shared LibreOffice converter; if unavailable the caller
            # falls back to serving the .docx.
            from app.utils.convert import convert_docx_to_pdf

            return convert_docx_to_pdf(self._docx_bytes()) or self._docx_bytes()
        return self._docx_bytes()

    def _docx_bytes(self) -> bytes:
        buf = io.BytesIO()
        self.doc.save(buf)
        return buf.getvalue()

    @property
    def page_count(self) -> int:
        # DOCX has no fixed page count until rendered; return 0 (UI handles it).
        return 0

    def supported_outputs(self) -> List[str]:
        return ["docx", "pdf"]
