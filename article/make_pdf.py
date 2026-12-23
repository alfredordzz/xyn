"""README.md to PDF. Needs the `markdown` package and Chrome."""
import subprocess, sys
from pathlib import Path
import markdown
here = Path(__file__).resolve().parent
css = """@page{size:Letter;margin:20mm 21mm} body{font:11pt/1.5 Georgia,'DejaVu Serif',serif;color:#1f2937} h1{font:700 23pt/1.15 Helvetica,Arial,sans-serif;margin:0 0 8pt;color:#111}
h2{font:700 13.5pt/1.3 Helvetica,Arial,sans-serif;margin:17pt 0 5pt;color:#111;break-after:avoid} p,ul{margin:0 0 8pt} li{margin-bottom:4pt;break-inside:avoid} a{color:#1d4ed8;text-decoration:none}
table{border-collapse:collapse;width:100%;font:9.5pt/1.4 Helvetica,Arial,sans-serif;margin:4pt 0 9pt} th,td{border-bottom:1px solid #d1d5db;padding:5pt 7pt;text-align:left;vertical-align:top} th{background:#f3f4f6} tr,pre,table{break-inside:avoid}
td:nth-child(2){width:27%} td:nth-child(3){width:35%} pre{background:#f6f7f8;border-left:3px solid #9ca3af;padding:8pt 10pt;font-size:8.8pt;line-height:1.45} code{font-family:'DejaVu Sans Mono',monospace;font-size:.92em} hr{border:0;border-top:1px solid #d1d5db;margin:14pt 0} hr+p{font-size:9.5pt}"""
html = here / "article.html"
html.write_text(f"<!doctype html><html lang=en><meta charset=utf-8><title>I built a programming language for AI agents</title><style>{css}</style>" + markdown.markdown((here / "README.md").read_text(), extensions=["tables", "fenced_code"]))
out = here / "I built a programming language for AI agents.pdf"
subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={out}", html.as_uri()], check=True, capture_output=True)
html.unlink()
