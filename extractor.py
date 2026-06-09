"""PDF extractor module built with orbyt."""

from __future__ import annotations

import os

import fitz

from orbyt import DEFAULT_ACTION, Flow, Result, SharedStore, new_node


def extract(pdf_path: str, output_dir: str = "output") -> SharedStore:
    """Extract text, images, and tables from a PDF.

    Returns a SharedStore with keys: pdf, text, images, tables.
    """
    shared = SharedStore()
    shared.set("path", pdf_path)
    shared.set("output_dir", output_dir)
    build_flow().run_flow(shared)
    return shared


def build_flow() -> Flow:
    load = new_node().with_name("load").with_prep_func(lambda s: Result(s.get_string("path"))).with_exec_func(_load).with_post_func(_store("pdf"))
    text = new_node().with_name("text").with_prep_func(_get("pdf")).with_exec_func(_extract_text).with_post_func(_store("text"))
    images = new_node().with_name("images").with_prep_func(_prep_images).with_exec_func(_extract_images).with_post_func(_store("images"))
    tables = new_node().with_name("tables").with_prep_func(_get("pdf")).with_exec_func(_extract_tables).with_post_func(_store("tables"))

    return (
        Flow(load, name="PDF Extractor")
        .connect(load, DEFAULT_ACTION, text)
        .connect(text, DEFAULT_ACTION, images)
        .connect(images, DEFAULT_ACTION, tables)
    )


def _get(key):
    return lambda s: Result(s.get_dict(key))


def _store(key):
    return lambda s, p, e: s.set(key, e.value) or DEFAULT_ACTION


def _prep_images(s: SharedStore) -> Result:
    return Result({"pdf": s.get_dict("pdf"), "output_dir": s.get_string_or("output_dir", "output")})


def _load(r: Result) -> Result:
    path = r.must_string()
    doc = fitz.open(path)
    return Result({"doc": doc, "path": path, "pages": len(doc), "metadata": doc.metadata})


def _extract_text(r: Result) -> Result:
    data = r.must_dict()
    doc, pages = data["doc"], data["pages"]
    page_data = []
    for i in range(pages):
        t = doc.load_page(i).get_text()
        page_data.append({"page": i + 1, "text": t, "words": len(t.split()), "chars": len(t)})
    full = "".join(p["text"] for p in page_data)
    return Result({"full_text": full, "pages": page_data, "words": len(full.split()), "chars": len(full)})


def _extract_images(r: Result) -> Result:
    data = r.must_dict()
    pdf, output_dir = data["pdf"], data["output_dir"]
    doc, pages = pdf["doc"], pdf["pages"]
    os.makedirs(output_dir, exist_ok=True)

    images, seen = [], set()
    for i in range(pages):
        for img in doc.load_page(i).get_images(full=True):
            xref = img[0]
            if xref in seen:
                continue
            seen.add(xref)
            bi = doc.extract_image(xref)
            filename = f"img{len(images) + 1}.{bi['ext']}"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, "wb") as f:
                f.write(bi["image"])
            images.append({"file": filename, "page": i + 1, "width": bi["width"], "height": bi["height"], "ext": bi["ext"], "bytes": len(bi["image"])})
    return Result({"items": images, "count": len(images)})


def _extract_tables(r: Result) -> Result:
    data = r.must_dict()
    doc, pages = data["doc"], data["pages"]
    tables = []
    for i in range(pages):
        for table in doc.load_page(i).find_tables().tables:
            rows = table.extract()
            if rows:
                tables.append({"page": i + 1, "headers": rows[0], "rows": rows[1:], "cols": len(rows[0]), "row_count": len(rows) - 1})
    return Result({"items": tables, "count": len(tables)})
