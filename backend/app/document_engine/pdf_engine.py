"""PDF document engine.

Preserves the visual layout of a PDF resume while replacing only the textual
content. It uses PyMuPDF's redaction + re-insertion technique so that:

  * images, vector art, tables and backgrounds are untouched,
  * hyperlink annotations are never redacted (we skip lines that intersect them),
  * the exact embedded font is reused for the inserted text,
  * selectable text and proper pagination are maintained.
"""
from __future__ import annotations

import io
import os
import re
import tempfile
from typing import Dict, List, Optional

import fitz  # PyMuPDF

from app.document_engine.base import DocumentEngine
from app.document_engine.hyperlinks import pdf_rect_intersects_link
from app.logging_config import get_logger
from app.utils.text import looks_like_link

logger = get_logger("doc_engine.pdf")

_EMBEDDED_EXTS = (".ttf", ".otf", ".ttc")


def _to_rgb(cint: int):
    return (
        ((cint >> 16) & 255) / 255.0,
        ((cint >> 8) & 255) / 255.0,
        (cint & 255) / 255.0,
    )


def _is_heading_like(text: str) -> bool:
    words = text.split()
    if 1 <= len(words) <= 3 and text == text.upper() and any(c.isalpha() for c in text):
        return True
    return False


class _Unit:
    __slots__ = (
        "page", "text", "rect", "cx", "cy",
        "fontname", "size", "color",
    )


class PdfEngine(DocumentEngine):
    """Engine for .pdf resumes with layout preservation."""

    def __init__(self, data: bytes):
        super().__init__(data)
        self.doc = fitz.open(stream=data, filetype="pdf")
        self._units: List[_Unit] = []
        self._lines: List[str] = []
        self._temp_files: List[str] = []
        self._build_index()

    def _register_fonts(self, page, font_map: Dict[str, int]) -> Dict[str, str]:
        """Register embedded TrueType/OpenType fonts on the page.

        Returns a mapping from the original base font name to the font name
        that should be passed to insert_text (a registered name, or the
        original base name when embedding is not possible).
        """
        registered: Dict[str, str] = {}
        idx = 0
        for basefont, xref in font_map.items():
            try:
                basename, ext, stream = self.doc.extract_font(xref)
                if stream and ext.lower() in _EMBEDDED_EXTS:
                    fd, path = tempfile.mkstemp(suffix=ext.lower())
                    with os.fdopen(fd, "wb") as f:
                        f.write(stream)
                    self._temp_files.append(path)
                    name = f"Emb{idx}"
                    idx += 1
                    page.insert_font(fontname=name, fontfile=path)
                    registered[basefont] = name
            except Exception as exc:  # pragma: no cover
                logger.debug("Font registration failed for %s: %s", basefont, exc)
        return registered

    def _build_index(self) -> None:
        for pi in range(self.doc.page_count):
            page = self.doc[pi]
            font_map: Dict[str, int] = {}
            try:
                for xref, _ext, _ftype, basefont, _name, _enc in page.get_fonts():
                    font_map[basefont] = xref
            except Exception:  # pragma: no cover
                font_map = {}
            registered = self._register_fonts(page, font_map)

            d = page.get_text("dict")
            for block in d.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    spans = line.get("spans", [])
                    if not spans:
                        continue
                    text = " ".join(s["text"] for s in spans).strip()
                    if not text:
                        continue
                    rect = fitz.Rect(line["bbox"])
                    rewritable = not (
                        looks_like_link(text)
                        or _is_heading_like(text)
                        or pdf_rect_intersects_link(rect, page)
                    )
                    if not rewritable:
                        continue
                    span0 = spans[0]
                    basefont = span0.get("font", "")
                    unit = _Unit()
                    unit.page = pi
                    unit.text = text
                    unit.rect = rect
                    unit.cx = (rect.x0 + rect.x1) / 2
                    unit.cy = (rect.y0 + rect.y1) / 2
                    unit.fontname = registered.get(basefont, basefont) or "helv"
                    unit.size = span0.get("size", 11)
                    unit.color = _to_rgb(span0.get("color", 0))
                    self._units.append(unit)
                    self._lines.append(text)

    def extract_lines(self) -> List[str]:
        return list(self._lines)

    def apply_lines(self, new_lines: List[str]) -> None:
        if len(new_lines) != len(self._lines):
            logger.warning(
                "PDF line count mismatch: %d tailored vs %d originals",
                len(new_lines),
                len(self._lines),
            )
        for unit, new_text in zip(self._units, new_lines):
            self._replace(unit, new_text)

    def _replace(self, unit: _Unit, new_text: str) -> bool:
        page = self.doc[unit.page]
        candidates = [unit.text, re.sub(r"\s+", " ", unit.text), unit.text.replace("  ", " ")]
        rects = []
        for cand in candidates:
            rects = page.search_for(cand)
            if rects:
                break
        if not rects:
            logger.debug("Could not locate text for replacement; skipping: %.40s", unit.text)
            return False
        best = min(
            rects,
            key=lambda r: abs((r.x0 + r.x1) / 2 - unit.cx)
            + abs((r.y0 + r.y1) / 2 - unit.cy),
        )
        # Remove the original text without painting over the background.
        page.add_redact_annot(best, fill=None)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE)
        baseline = best.y1 - unit.size * 0.18
        page.insert_text(
            (best.x0, baseline),
            new_text,
            fontname=unit.fontname,
            fontsize=unit.size,
            color=unit.color,
        )
        return True

    def save(self, output_format: str = "pdf") -> bytes:
        buf = io.BytesIO()
        self.doc.save(buf)
        self.doc.close()
        for p in self._temp_files:
            try:
                os.remove(p)
            except OSError:  # pragma: no cover
                pass
        return buf.getvalue()

    @property
    def page_count(self) -> int:
        return self.doc.page_count

    def supported_outputs(self) -> List[str]:
        return ["pdf"]
