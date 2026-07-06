"""Document engine base interface and factory."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from app.logging_config import get_logger

logger = get_logger("doc_engine.base")


class DocumentEngine(ABC):
    """Abstract document engine.

    Lifecycle:
        eng = get_engine(fmt, data)
        lines = eng.extract_lines()          # original rewritable lines, in order
        new_lines = <ai.rewrite_lines(lines)> # tailored lines, same order/length
        eng.apply_lines(new_lines)           # mutate in-memory document
        out_bytes = eng.save(output_format)  # serialize
    """

    def __init__(self, data: bytes):
        self.data = data

    @abstractmethod
    def extract_lines(self) -> List[str]:
        """Return the list of rewritable text lines in document order."""

    @abstractmethod
    def apply_lines(self, new_lines: List[str]) -> None:
        """Replace each rewritable line with the tailored version."""

    @abstractmethod
    def save(self, output_format: str = "docx") -> bytes:
        """Serialize the (possibly modified) document to bytes."""

    @property
    @abstractmethod
    def page_count(self) -> int:
        ...

    def supported_outputs(self) -> List[str]:
        """Formats this engine can export to."""
        return ["docx", "pdf"]


def get_engine(fmt: str, data: bytes) -> DocumentEngine:
    """Instantiate the appropriate engine for the uploaded resume format."""
    fmt = (fmt or "").lower()
    if fmt in ("docx", "doc"):
        from app.document_engine.docx_engine import DocxEngine

        return DocxEngine(data)
    if fmt == "pdf":
        from app.document_engine.pdf_engine import PdfEngine

        return PdfEngine(data)
    raise ValueError(f"Unsupported resume format: {fmt}")
