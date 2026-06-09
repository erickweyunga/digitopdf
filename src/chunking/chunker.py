"""Split extracted text into manageable chunks for LLM processing."""

from __future__ import annotations


def chunk_text(text: str, max_chars: int = 8000, overlap: int = 200) -> list[dict]:
    """Split text into overlapping chunks."""
    if not text.strip():
        return []

    chunks = []
    start = 0
    while start < len(text):
        end = start + max_chars
        chunk = text[start:end]
        chunks.append({
            "index": len(chunks),
            "text": chunk,
            "start": start,
            "end": min(end, len(text)),
            "chars": len(chunk),
        })
        start += max_chars - overlap

    return chunks
