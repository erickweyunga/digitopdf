"""Basic tests for the PDF extractor."""

from src.chunking import chunk_text


def test_chunk_text():
    text = "word " * 100
    chunks = chunk_text(text, max_chars=50, overlap=10)
    assert len(chunks) > 1
    assert all(c["chars"] <= 50 for c in chunks)


def test_chunk_empty():
    assert chunk_text("") == []
    assert chunk_text("   ") == []
