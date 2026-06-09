"""Prompt templates for PDF analysis."""

SUMMARIZE = "Summarize this document concisely:\n\n{text}"

EXTRACT_ENTITIES = (
    "Extract key entities. Return JSON list with 'name', 'type' "
    "(person/org/date/location/amount), 'context' fields.\n\n{text}"
)

ANALYZE_TABLE = "Analyze this table briefly:\n\n{table}"
