#!/usr/bin/env python3
"""Make a PDF from the report or the fix guide.

  python3 make_pdf.py REPORT.md [REPORT.pdf]

Needs only Python and an installed Chrome, Chromium or Edge. Set CHROME_PATH if the
browser is not found. Without a browser it keeps an HTML file that you can open and
print to PDF. Nothing is sent to an online service.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CSS = """@page{size:A4;margin:16mm 14mm 18mm;@bottom-left{content:"Confidential, internal use";font:7.5pt Arial;color:#5b6675}
@bottom-right{content:counter(page) " / " counter(pages);font:7.5pt Arial;color:#5b6675}}
*{box-sizing:border-box}body{font:9.6pt/1.45 "Liberation Sans",Arial,sans-serif;color:#1d2530;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
h1{font-size:23pt;line-height:1.15;margin:0 0 8pt}h2{font-size:15pt;margin:20pt 0 6pt}h3{font-size:13.5pt;margin:16pt 0 5pt}h4{font-size:12pt;margin:14pt 0 4pt;color:#1a5fa8}h5{font-size:11.5pt;margin:12pt 0 4pt}
h1,h2,h3,h4,h5{break-after:avoid}.item{padding-top:9pt;border-top:1.2pt solid #1d2530;color:#1d2530}
p{margin:0 0 6pt}ul,ol{margin:0 0 6pt;padding-left:16pt}li{margin:2pt 0}a{color:#1a5fa8;text-decoration:none}
table{width:100%;border-collapse:collapse;margin:4pt 0 10pt}th,td{text-align:left;vertical-align:top;padding:3.5pt 5pt;border-bottom:.6pt solid #d5dae1}th{border-bottom:1pt solid #1d2530}tr{break-inside:avoid}thead{display:table-header-group}
code{font:.88em "Liberation Mono",Menlo,Consolas,monospace;overflow-wrap:anywhere}pre{font:7.6pt/1.42 "Liberation Mono",Menlo,Consolas,monospace;background:#f5f6f8;border:.6pt solid #d5dae1;padding:5pt 6pt;margin:3pt 0 8pt;white-space:pre-wrap;overflow-wrap:anywhere;break-inside:avoid}
pre.long{break-inside:auto}pre span{display:block;min-height:1.42em}pre .hit{background:#fff0b3}.proof{break-after:avoid}
.b{display:inline-block;font-size:8pt;font-weight:bold;padding:1pt 5pt;border-radius:2pt;color:#fff}.High{background:#a92828}.Medium{background:#96600a}.Low{background:#4d6070}
.lab{padding:4pt 7pt;border:.9pt solid #7a8492;break-inside:avoid}.WARNING{border-color:#a92828;background:#fbefef}.CAUTION{border-color:#96600a;background:#fdf6e9}"""


def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        s = html.escape(part)
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
        s = re.sub(r"\[(High|Medium|Low)\]", r'<span class="b \1">\1</span>', s)
        out.append(s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", "".join(out))


def cells(row):
    row = re.sub(r"\\\|", "\0", row.strip().strip("|"))
    return [inline(c.strip().replace("\0", "|")) for c in row.split("|")]


def code(lines):
    size = " class=long" if len(lines) > 45 else ""
    rows = "".join(f"<span{' class=hit' if re.match(r'> *[0-9]+ [|]', x) else ''}>{html.escape(x)}</span>" for x in lines)
    return f"<pre{size}>{rows}</pre>"


ITEM = re.compile(r"^(\s*)([-*]|\d+[.)])\s+(.*)$")


def convert(text):
    rows, out, i, stack = text.splitlines(), [], 0, []

    def close(depth=0):
        while len(stack) > depth:
            out.append(f"</li></{stack.pop()[1]}>")

    while i < len(rows):
        row = rows[i]
        fence = re.match(r"^\s*(`{3,})", row)
        item = ITEM.match(row)
        if fence:
            block, i = [], i + 1
            while i < len(rows) and rows[i].strip() != fence[1]:
                block.append(rows[i])
                i += 1
            out.append(code(block))
        elif not row.strip():
            pass
        elif item:
            indent, kind = len(item[1]), "ul" if item[2] in "-*" else "ol"
            while stack and (stack[-1][0] > indent or (stack[-1][0] == indent and stack[-1][1] != kind)):
                close(len(stack) - 1)
            if stack and stack[-1][0] == indent:
                out.append("</li>")
            else:
                start = f' start="{int(item[2][:-1])}"' if kind == "ol" else ""
                out.append(f"<{kind}{start}>")
                stack.append((indent, kind))
            words = [item[3]]
            while i + 1 < len(rows) and rows[i + 1].startswith("  ") and rows[i + 1].strip() \
                    and not ITEM.match(rows[i + 1]) and not rows[i + 1].lstrip().startswith("```"):
                i += 1
                words.append(rows[i].strip())
            out.append("<li>" + inline(" ".join(words)))
        elif row.startswith("#"):
            close()
            m = re.match(r"^(#+)\s*(.*)$", row)
            level = min(len(m[1]), 5)
            kind = " class=item" if re.match(r"(Task )?\d+\. \[", m[2]) else ""
            out.append(f"<h{level}{kind}>{inline(m[2])}</h{level}>")
        elif row.startswith("|"):
            close()
            table = []
            while i < len(rows) and rows[i].startswith("|"):
                table.append(rows[i])
                i += 1
            i -= 1
            body = [r for r in table[1:] if not re.fullmatch(r"[|\s:-]+", r)]
            out.append("<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cells(table[0])) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in cells(r)) + "</tr>" for r in body) + "</tbody></table>")
        else:
            label = re.match(r"\s*\*\*(WARNING|CAUTION|NOTE|Proof)", row)
            if not label and not row.startswith("  "):
                # A numbered list continues after a note or a code block.
                close()
            words = [row.strip()]
            while i + 1 < len(rows) and rows[i + 1].strip() and not ITEM.match(rows[i + 1]) \
                    and not re.match(r"\s*(#|\||```)", rows[i + 1]):
                i += 1
                words.append(rows[i].strip())
            name = label[1] if label else ""
            kind = f' class="lab {name}"' if name and name != "Proof" else ' class="proof"' if name else ""
            out.append(f"<p{kind}>{inline(' '.join(words))}</p>")
        i += 1
    close()
    return "\n".join(out)


def browser():
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"]
    paths = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for base in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(base):
            paths += [os.path.join(os.environ[base], r"Google\Chrome\Application\chrome.exe"),
                      os.path.join(os.environ[base], r"Microsoft\Edge\Application\msedge.exe")]
    found = [os.environ.get("CHROME_PATH")] + [shutil.which(n) for n in names] + paths
    return next((f for f in found if f and os.path.exists(f)), None)


def main():
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    source = Path(sys.argv[1])
    target = Path(sys.argv[2] if len(sys.argv) == 3 else source.with_suffix(".pdf")).resolve()
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    title = next((r[2:].strip() for r in text.splitlines() if r.startswith("# ")), source.stem)
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f"<style>{CSS}</style></head><body>{convert(text)}</body></html>")
    web = target.with_suffix(".html")
    app = browser()
    if not app:
        web.write_text(page, encoding="utf-8")
        print(f"No browser found. Open {web} and print it to PDF.")
        return 1
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder) / "page.html"
        temp.write_text(page, encoding="utf-8")
        made = Path(folder) / "page.pdf"
        command = [app, "--headless", "--disable-gpu", "--no-first-run", "--disable-background-networking",
                   "--disable-component-update", "--disable-sync", "--no-pdf-header-footer", f"--user-data-dir={folder}/profile",
                   f"--print-to-pdf={made}", temp.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.insert(1, "--no-sandbox")  # Chrome does not start as root without this
        try:
            subprocess.run(command, capture_output=True, timeout=120, check=False)
        except subprocess.TimeoutExpired:
            pass
        if made.exists() and made.stat().st_size:
            shutil.copyfile(made, target)
            print(f"Wrote {target}")
            return 0
    web.write_text(page, encoding="utf-8")
    print(f"The browser did not make the PDF. Open {web} and print it to PDF.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
