"""PDF metadata parser (used for reporting / stage logging)."""
from __future__ import annotations

from typing import Dict, List

import fitz  # PyMuPDF


def extract_pdf_meta(stream: bytes) -> Dict:
    """Extract text, hyperlinks, and structure from a PDF (read-only)."""
    doc = fitz.open(stream=stream, filetype="pdf")
    texts: List[str] = []
    hyperlinks: List[Dict[str, str]] = []
    headings: List[str] = []

    for page in doc:
        texts.append(page.get_text("text"))
        for link in page.get_links():
            uri = link.get("uri") or ""
            rect = link.get("from")
            anchor = ""
            if rect:
                try:
                    anchor = page.get_text("text", clip=rect).strip().split("\n")[0]
                except Exception:
                    anchor = ""
            hyperlinks.append({"text": anchor, "url": uri})

    full_text = "\n".join(texts)
    # crude heading detection: short lines that are Title-cased
    for line in full_text.split("\n"):
        line = line.strip()
        if 3 <= len(line) <= 40 and line == line.title() and line.isalpha():
            headings.append(line)

    return {
        "text": full_text,
        "hyperlinks": hyperlinks,
        "headings": headings[:50],
        "page_count": doc.page_count,
        "hyperlink_count": len(hyperlinks),
    }
