"""Hyperlink utilities shared by the document engines.

Preserving hyperlinks is a NON-NEGOTIABLE requirement. These helpers let the
engines detect runs/lines that must NOT be rewritten, and let the PDF engine
avoid redacting over link annotations.
"""
from __future__ import annotations

import fitz
from docx.oxml.ns import qn


def is_run_in_hyperlink(run) -> bool:
    """Return True if a python-docx run lives inside a w:hyperlink element."""
    parent = run._r.getparent()
    return parent is not None and parent.tag == qn("w:hyperlink")


def is_run_in_field(run) -> bool:
    """Return True if a run is part of a Word field (e.g. PAGE, TOC)."""
    el = run._r
    while el is not None:
        tag = el.tag
        if tag in (qn("w:fldSimple"), qn("w:fldChar"), qn("w:instrText")):
            return True
        el = el.getparent()
    return False


def is_rewritable_run(run) -> bool:
    """A run whose text we are allowed to rewrite."""
    if is_run_in_hyperlink(run):
        return False
    if is_run_in_field(run):
        return False
    return True


def pdf_rect_intersects_link(rect, page) -> bool:
    """Check whether a rectangle overlaps any link annotation on the page."""
    try:
        for link in page.get_links():
            lrect = link.get("from")
            if lrect and fitz.Rect(lrect).intersects(rect):
                return True
    except Exception:  # pragma: no cover
        return False
    return False
