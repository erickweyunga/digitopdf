"""AI-powered PDF analysis flow built with orbyt."""

from __future__ import annotations

import base64
import os

from orbyt import DEFAULT_ACTION, Flow, Result, SharedStore, new_node
from ai import get_client, ask, describe_image


def analyze(shared: SharedStore, model: str = "gpt-4.1-mini") -> SharedStore:
    """Run AI analysis on previously extracted PDF content."""
    client, model = get_client(model)
    shared.set("_client", client)
    shared.set("_model", model)
    build_analysis_flow().run_flow(shared)
    return shared


def build_analysis_flow() -> Flow:
    summarize = (
        new_node()
         .with_name("summarize")
         .with_prep_func(_prep_text)
         .with_exec_func(_summarize)
         .with_post_func(_store("summary"))
    )
    entities = (
        new_node()
        .with_name("entities")
        .with_prep_func(_prep_text)
        .with_exec_func(_extract_entities)
        .with_post_func(_store("entities"))
    )
    table_analysis = (
        new_node()
        .with_name("analyze_tables")
        .with_prep_func(_prep_tables)
        .with_exec_func(_analyze_tables)
        .with_post_func(_store("table_analysis"))
    )
    image_analysis = (
        new_node()
        .with_name("analyze_images")
        .with_prep_func(_prep_images)
        .with_exec_func(_analyze_images)
        .with_post_func(_store("image_analysis"))
    )

    return (
        Flow(summarize, name="PDF Analyzer")
        .connect(summarize, DEFAULT_ACTION, entities)
        .connect(entities, DEFAULT_ACTION, table_analysis)
        .connect(table_analysis, DEFAULT_ACTION, image_analysis)
    )


def _store(key):
    return lambda s, p, e: s.set(key, e.value) or DEFAULT_ACTION


def _prep_text(s: SharedStore) -> Result:
    return Result({
        "text": (s.get_dict("text") or {}).get("full_text", "")[:8000],
        "client": s.get("_client")[0],
        "model": s.get_string("_model"),
    })


def _prep_tables(s: SharedStore) -> Result:
    return Result({
        "tables": (s.get_dict("tables") or {}).get("items", []),
        "client": s.get("_client")[0],
        "model": s.get_string("_model"),
    })


def _prep_images(s: SharedStore) -> Result:
    return Result({
        "images": (s.get_dict("images") or {}).get("items", []),
        "output_dir": s.get_string_or("output_dir", "output"),
        "client": s.get("_client")[0],
        "model": s.get_string("_model"),
    })


def _summarize(r: Result) -> Result:
    data = r.must_dict()
    if not data["text"].strip():
        return Result({"summary": "No text content."})
    return Result({"summary": ask(data["client"], data["model"],
        f"Summarize this document concisely:\n\n{data['text']}")})


def _extract_entities(r: Result) -> Result:
    data = r.must_dict()
    if not data["text"].strip():
        return Result({"raw": "[]"})
    return Result({"raw": ask(data["client"], data["model"],
        f"Extract key entities. Return JSON list with 'name', 'type' (person/org/date/location/amount), 'context' fields.\n\n{data['text']}")})


def _analyze_tables(r: Result) -> Result:
    data = r.must_dict()
    if not data["tables"]:
        return Result({"analyses": [], "count": 0})
    analyses = []
    for tbl in data["tables"]:
        table_str = f"Headers: {tbl['headers']}\nRows: {tbl['rows'][:10]}"
        analyses.append({
            "page": tbl["page"],
            "analysis": ask(data["client"], data["model"], f"Analyze this table briefly:\n\n{table_str}"),
        })
    return Result({"analyses": analyses, "count": len(analyses)})


def _analyze_images(r: Result) -> Result:
    data = r.must_dict()
    if not data["images"]:
        return Result({"descriptions": [], "count": 0})
    descriptions = []
    for img in data["images"]:
        filepath = os.path.join(data["output_dir"], img["file"])
        if not os.path.exists(filepath):
            continue
        with open(filepath, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        descriptions.append({
            "file": img["file"],
            "page": img["page"],
            "description": describe_image(data["client"], data["model"], b64, img["ext"]),
        })
    return Result({"descriptions": descriptions, "count": len(descriptions)})
