"""
12_export_docs_pdf.py: Export every BA document in docs/ to a formatted PDF (deliverables/docs_pdf/), and copy the
diagram PNG previews next to their draw.io sources (diagrams/png/).

Markdown -> HTML (python-markdown, tables) -> PDF (headless Google Chrome). Mermaid blocks are replaced by a note,
since the table next to them carries the same content.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import markdown

from lo_common import ROOT

DOCS = ROOT / "docs"
OUT = ROOT / "deliverables" / "docs_pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
@page { size: A4; margin: 15mm 14mm 15mm 14mm; }
body { font-family: "Helvetica Neue", Arial, sans-serif; color: #1b2631; font-size: 9.4pt; line-height: 1.42; }
h1 { color: #1F3A5F; font-size: 18pt; border-bottom: 2px solid #1F3A5F; padding-bottom: 4px; margin: 0 0 10px; }
h2 { color: #1F3A5F; font-size: 12.5pt; margin: 16px 0 6px; page-break-after: avoid; }
h3 { color: #2A7F8E; font-size: 10.5pt; margin: 12px 0 4px; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 6px 0 10px; font-size: 8.3pt; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #1F3A5F; color: #fff; text-align: left; padding: 4px 6px; }
td:first-child { white-space: nowrap; }
td { padding: 3.5px 6px; border-bottom: 1px solid #e3e8ee; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f6f8fb; }
blockquote { background: #EEF3F8; border-left: 4px solid #2A7F8E; margin: 8px 0; padding: 6px 12px; }
blockquote p { margin: 4px 0; }
code { font-family: Menlo, monospace; font-size: 8pt; background: #f2f4f7; padding: 0 3px; border-radius: 2px; }
pre { background: #f2f4f7; padding: 8px; font-size: 7.8pt; white-space: pre-wrap; }
img { max-width: 100%; display: block; margin: 6px auto; page-break-inside: avoid; }
hr { border: 0; border-top: 1px solid #e3e8ee; margin: 12px 0; }
a { color: #1F3A5F; text-decoration: none; }
.foot { font-size: 7.5pt; color: #8a96a3; margin-top: 18px; border-top: 1px solid #e3e8ee; padding-top: 4px; }
"""


def md_to_html(md: str) -> str:
    md = re.sub(r"```mermaid.*?```", "> *Diagram shown as a table below (Mermaid renders on GitHub).*", md, flags=re.S)
    # Markdown line breaks used in tables are already <br>; keep them
    html = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    # keep IDs such as US-06 or BRULE-03 on one line (non-breaking hyphen), outside links and code
    return re.sub(r"(?<![\w/.-])(US|TC|FR|NFR|BR|BRULE|DR|EP|OBJ|KPI|GAP|RC|TB|PP|INT|SH|H|A|R|F|AK|OQ|D|MCF-LO)-(\d+)\b",
                  r"\1&#8209;\2", html)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = sorted(DOCS.glob("[0-9][0-9]_*.md")) + [DOCS / "assumptions.md"]
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for f in files:
            body = md_to_html(f.read_text(encoding="utf-8"))
            html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><base href='{DOCS.as_uri()}/'>"
                    f"<title>{f.stem}</title><style>{CSS}</style></head><body>{body}"
                    f"<div class='foot'>Loan Origination Process Improvement · {f.name} · Meridian Consumer Finance is fictional; "
                    f"process data: BPI Challenge 2017 (4TU.ResearchData)</div></body></html>")
            src = tmp / f"{f.stem}.html"
            src.write_text(html, encoding="utf-8")
            pdf = OUT / f"{f.stem}.pdf"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={tmp}/profile",
                            "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={pdf}", src.as_uri()],
                           capture_output=True, text=True, timeout=180)
            from pypdf import PdfReader
            print(f"{pdf.relative_to(ROOT)}: {len(PdfReader(pdf).pages)} pages")

    png = ROOT / "diagrams" / "png"
    png.mkdir(exist_ok=True)
    for name, dest in [("sipoc.png", "01_sipoc.png"), ("as_is_bpmn.png", "02_as_is_bpmn.png"),
                       ("03_fishbone_lost_applicants.png", "03_fishbone_lost_applicants.png"),
                       ("04_fishbone_incomplete_files.png", "04_fishbone_incomplete_files.png"), ("to_be_bpmn.png", "05_to_be_bpmn.png")]:
        shutil.copy(DOCS / "img" / name, png / dest)
    print(f"copied diagram previews to {png.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
