"""PDF extractor + AI analyzer."""

import sys

from extractor import extract
from analyzer import analyze


path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"
output = sys.argv[2] if len(sys.argv) > 2 else "output"

shared = extract(path, output)

pdf = shared.get_dict("pdf")
text = shared.get_dict("text")
images = shared.get_dict("images")
tables = shared.get_dict("tables")
print(f"{pdf['path']}: {pdf['pages']} pages, {text['words']} words, {images['count']} images, {tables['count']} tables")

print("Analyzing...")
shared = analyze(shared)

summary = shared.get_dict("summary")
entities = shared.get_dict("entities")
table_analysis = shared.get_dict("table_analysis")
image_analysis = shared.get_dict("image_analysis")

print(f"\n--- Summary ---\n{summary.get('summary', '')}")
print(f"\n--- Entities ---\n{entities.get('raw', '[]')}")

for t in (table_analysis or {}).get("analyses", []):
    print(f"\n--- Table (page {t['page']}) ---\n{t['analysis']}")

for img in (image_analysis or {}).get("descriptions", []):
    print(f"\n--- {img['file']} (page {img['page']}) ---\n{img['description']}")
