"""Entry point for digitopdf."""

import sys

from src.ingestion import load_pdf
from src.analysis import analyze
from src.utils import config, format_summary


path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"

shared = load_pdf(path, config.output_dir)
shared = analyze(shared)

print(format_summary(shared))
