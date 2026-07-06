"""Plain-text parser."""
from __future__ import annotations

from typing import Union


def read_txt(content: Union[bytes, str]) -> str:
    """Decode plain text from bytes or pass through a string."""
    if isinstance(content, str):
        return content
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            return content.decode(enc)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="replace")
