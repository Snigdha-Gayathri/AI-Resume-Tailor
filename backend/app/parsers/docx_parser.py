"""DOCX metadata parser (used for reporting / stage logging)."""
from __future__ import annotations

from typing import Dict, List

from docx import Document
from docx.oxml.ns import qn


def extract_docx_meta(path_or_stream) -> Dict:
    """Extract text, hyperlinks, and section headings from a DOCX file.

    This is a read-only metadata extraction used for the ATS report and
    processing logs. The actual rewriting is handled by document_engine.
    """
    doc = Document(path_or_stream)
    paragraphs_text: List[str] = []
    hyperlinks: List[Dict[str, str]] = []
    headings: List[str] = []

    rels = _collect_hyperlinks(doc)

    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt:
            paragraphs_text.append(txt)
        if p.style and p.style.name and p.style.name.startswith("Heading"):
            headings.append(txt)
        # collect hyperlink texts
        for hl in p._p.iter(qn("w:hyperlink")):
            rid = hl.get(qn("r:id")) or hl.get(qn("w:anchor"))
            url = rels.get(rid, "")
            for t in hl.iter(qn("w:t")):
                if t.text:
                    hyperlinks.append({"text": t.text, "url": url})

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if p.text.strip():
                        paragraphs_text.append(p.text.strip())

    full_text = "\n".join(paragraphs_text)
    return {
        "text": full_text,
        "hyperlinks": hyperlinks,
        "headings": headings,
        "paragraph_count": len(paragraphs_text),
        "hyperlink_count": len(hyperlinks),
    }


def _collect_hyperlinks(doc: Document) -> Dict[str, str]:
    """Map relationship ids to target URLs across all parts."""
    out: Dict[str, str] = {}
    try:
        for rel in doc.part.rels.values():
            if "hyperlink" in rel.reltype:
                out[rel.rId] = rel.target_ref
    except Exception:  # pragma: no cover
        pass
    return out
