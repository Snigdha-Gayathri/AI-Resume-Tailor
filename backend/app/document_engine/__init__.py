"""Document engine package.

The document engine is responsible for the MOST IMPORTANT requirement:
preserving the exact look of the resume while only changing textual content
and keeping every hyperlink clickable.

Two engines are provided:
  * DocxEngine  - native .docx manipulation via python-docx (perfect fidelity)
  * PdfEngine   - layout-preserving in-place text replacement via PyMuPDF
"""
from app.document_engine.base import DocumentEngine, get_engine

__all__ = ["DocumentEngine", "get_engine"]
