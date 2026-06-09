"""Common helper functions."""

from __future__ import annotations

from orbyt import SharedStore


def format_summary(shared: SharedStore) -> str:
    """Format extraction + analysis results as a readable string."""
    parts = []

    pdf = shared.get_dict("pdf")
    text = shared.get_dict("text")
    images = shared.get_dict("images")
    tables = shared.get_dict("tables")

    if pdf:
        parts.append(f"{pdf['path']}: {pdf['pages']} pages, {text['words']} words, {images['count']} images, {tables['count']} tables")

    summary = shared.get_dict("summary")
    if summary:
        parts.append(f"\n--- Summary ---\n{summary.get('summary', '')}")

    entities = shared.get_dict("entities")
    if entities:
        parts.append(f"\n--- Entities ---\n{entities.get('raw', '[]')}")

    for t in (shared.get_dict("table_analysis") or {}).get("analyses", []):
        parts.append(f"\n--- Table (page {t['page']}) ---\n{t['analysis']}")

    for img in (shared.get_dict("image_analysis") or {}).get("descriptions", []):
        parts.append(f"\n--- {img['file']} (page {img['page']}) ---\n{img['description']}")

    return "\n".join(parts)
