"""Turn a markdown document into small, citable chunks.

The strategy is deliberately simple and easy to read: split a document on
its markdown headings, then keep each section together unless it grows past
a soft character budget, in which case it is split on paragraph breaks.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Soft upper bound on chunk size, in characters. Small enough to keep each
# chunk focused, large enough to preserve context.
MAX_CHARS = 900

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


@dataclass
class Chunk:
    content: str
    title: str
    source: str
    section: str


def _split_long(text: str) -> list[str]:
    """Split an over-long section into paragraph-sized pieces."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    pieces: list[str] = []
    current = ""
    for para in paragraphs:
        if current and len(current) + len(para) + 2 > MAX_CHARS:
            pieces.append(current)
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        pieces.append(current)
    return pieces


def chunk_markdown(text: str, source: str) -> list[Chunk]:
    """Break one markdown document into chunks.

    ``source`` is the file name, used later for citations and filtering.
    """
    lines = text.splitlines()

    # Document title: the first level-one heading, else the file name.
    title = source
    for line in lines:
        match = _HEADING.match(line)
        if match and len(match.group(1)) == 1:
            title = match.group(2).strip()
            break

    # Group lines into (section heading, body) pairs.
    sections: list[tuple[str, list[str]]] = []
    current_heading = title
    current_body: list[str] = []
    for line in lines:
        match = _HEADING.match(line)
        if match:
            if current_body:
                sections.append((current_heading, current_body))
            current_heading = match.group(2).strip()
            current_body = []
        else:
            current_body.append(line)
    if current_body:
        sections.append((current_heading, current_body))

    chunks: list[Chunk] = []
    for heading, body in sections:
        body_text = "\n".join(body).strip()
        if not body_text:
            continue
        for piece in _split_long(body_text):
            chunks.append(
                Chunk(
                    content=piece,
                    title=title,
                    source=source,
                    section=heading,
                )
            )
    return chunks
