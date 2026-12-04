"""Render paper/paper.md to paper/paper.pdf (needs the `markdown` package and Google Chrome or Chromium).

Usage:  python scripts/build_paper_pdf.py
"""
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

PAPER = Path(__file__).resolve().parents[1] / "paper"
CSS = """
@page { size: A4; margin: 22mm 20mm; }
body { font-family: "Times New Roman", Georgia, serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 17pt; text-align: center; line-height: 1.25; margin: 0 0 8pt; }
h1 + p { text-align: center; }
h2 { font-size: 12.5pt; margin: 16pt 0 4pt; border-bottom: 0.5pt solid #999; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 10pt 0 3pt; }
p, li { text-align: justify; }
table { border-collapse: collapse; margin: 6pt auto 10pt; font-size: 9pt; page-break-inside: avoid; }
th, td { border-top: 0.5pt solid #777; border-bottom: 0.5pt solid #777; padding: 2.5pt 6pt; text-align: left; }
th { background: #f1f1f1; }
img { display: block; max-width: 88%; margin: 6pt auto 12pt; page-break-inside: avoid; }
blockquote { margin: 4pt 0 6pt 18pt; font-style: italic; border: none; }
hr { border: none; border-top: 0.5pt solid #bbb; margin: 10pt 0; }
code { font-family: Menlo, monospace; font-size: 8.5pt; }
"""
CHROMES = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium", "chromium-browser"]

if __name__ == "__main__":
    body = markdown.markdown((PAPER / "paper.md").read_text(), extensions=["tables"])
    html = PAPER / "paper.html"
    html.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>Paper</title>"
                    f"<style>{CSS}</style></head><body>{body}</body></html>")
    chrome = next((c for c in CHROMES if Path(c).exists() or shutil.which(c)), None)
    if chrome is None:
        sys.exit("Chrome/Chromium not found; open paper/paper.html in a browser and print to PDF.")
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={PAPER / 'paper.pdf'}", html.as_uri()], check=True, capture_output=True)
    html.unlink()
    print("->", PAPER / "paper.pdf")
