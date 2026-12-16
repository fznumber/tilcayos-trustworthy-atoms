#!/usr/bin/env python3
"""Render the two-page scientific submission document to PDF.

Uses the optional ``markdown`` package and a local Chrome/Chromium installation.
The source of truth remains ``docs/team-submission.md``.
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "team-submission.md"
OUTPUT_DIR = ROOT / "submissions" / "reto-1-18" / "document"

CSS = """
@page { size: A4; margin: 1.35cm 1.55cm 1.25cm 1.55cm; }
body {
  font-family: "Liberation Sans", Arial, sans-serif;
  color: #172033;
  font-size: 9.6pt;
  line-height: 1.24;
  margin: 0;
}
h1 { color: #0f766e; font-size: 17pt; margin: 0 0 3pt 0; }
h2 { color: #0f766e; font-size: 11.2pt; margin: 8pt 0 3pt 0; }
h3 { font-size: 10pt; margin: 6pt 0 2pt 0; }
p { margin: 3.2pt 0; }
ul, ol { margin: 3pt 0 4pt 16pt; padding: 0; }
li { margin: 1pt 0; }
strong { color: #0f172a; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 5pt 0; font-size: 8.3pt; }
th { background: #dff5f1; color: #134e4a; text-align: left; }
th, td { border: 0.5pt solid #94a3b8; padding: 2.4pt 3pt; }
code { font-family: "Liberation Mono", monospace; font-size: 8.5pt; }
hr { border: 0; border-top: 0.6pt solid #99f6e4; margin: 5pt 0; }
a { color: #0f766e; text-decoration: none; }
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()

    browser = next(
        (
            candidate
            for candidate in ("google-chrome", "chromium", "chromium-browser")
            if shutil.which(candidate) is not None
        ),
        None,
    )
    if browser is None:
        raise FileNotFoundError("Chrome or Chromium is required to render the PDF")
    args.out.mkdir(parents=True, exist_ok=True)
    source_copy = args.out / "tilcayos-reto-1-18.md"
    source_copy.write_text(args.source.read_text(encoding="utf-8"), encoding="utf-8")
    body = markdown.markdown(
        args.source.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code", "sane_lists"],
    )
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
    html_path = args.out / "tilcayos-reto-1-18.html"
    html_path.write_text(html, encoding="utf-8")

    pdf = args.out / "tilcayos-reto-1-18.pdf"
    profile = tempfile.mkdtemp(prefix="chrome-pdf-")
    subprocess.run(
        [
            browser,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf}",
            html_path.resolve().as_uri(),
        ],
        check=True,
    )
    if not pdf.exists():
        raise FileNotFoundError(f"Chrome did not create {pdf}")
    info = subprocess.run(
        ["pdfinfo", str(pdf)],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    pages = next(
        line.split(":", 1)[1].strip()
        for line in info.splitlines()
        if line.startswith("Pages:")
    )
    page_size = next(
        line.split(":", 1)[1].strip()
        for line in info.splitlines()
        if line.startswith("Page size:")
    )
    if pages != "2":
        raise RuntimeError(f"expected exactly 2 A4 pages, got {pages}: {pdf}")
    if "A4" not in page_size:
        raise RuntimeError(f"expected A4 page size, got {page_size}: {pdf}")
    print(f"wrote {pdf} ({pages} pages, {page_size})")


if __name__ == "__main__":
    main()
