"""Rebuild everything: proposal.html, proposal.pdf, page-1.png, then run the check and its selftest.

  python build.py
"""
import html
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

CSS = """
:root { --blue:#0D76BD; --ink:#1d2733; --soft:#e8f2fa; --grey:#5b6773; }
* { box-sizing:border-box; }
html { background:#d9dee3; }
body { margin:0; font-family:"Palatino Linotype",Palatino,"Book Antiqua",serif; font-size:10.5pt;
  line-height:1.42; color:var(--ink); }
.page { width:210mm; height:296.5mm; margin:8mm auto; background:#fff; padding:15mm 17mm 12mm;
  overflow:hidden; position:relative; }
h1,h2,.sub,.meta,.notice,th,.foot,.ref b { font-family:Arial,Helvetica,sans-serif; }
h1 { font-size:19pt; line-height:1.18; color:var(--blue); margin:0 0 2mm; }
.sub { font-size:9.6pt; color:var(--grey); margin:0 0 3.5mm; }
.notice { font-size:9.2pt; line-height:1.35; background:var(--soft); border-left:1.6mm solid var(--blue);
  padding:2.4mm 3.5mm; margin:0 0 3mm; }
.meta { font-size:9pt; color:var(--grey); border-bottom:0.3mm solid var(--blue); padding-bottom:2.4mm;
  margin:0 0 1mm; }
h2 { font-size:12pt; color:var(--blue); margin:4.2mm 0 1.2mm; }
p { margin:0 0 2.2mm; text-align:left; }
ul { margin:0 0 1.8mm; padding-left:5mm; }
li { margin:0 0 0.9mm; }
.cite { color:var(--blue); }
table { border-collapse:collapse; width:100%; font-family:Arial,Helvetica,sans-serif; font-size:9.8pt;
  margin:1.5mm 0 2mm; }
th,td { padding:1.2mm 2.4mm; border-bottom:0.2mm solid #c3d4e2; text-align:left; }
th { background:var(--blue); color:#fff; font-weight:bold; }
td.n,th.n { text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
tr.total td { font-weight:bold; border-top:0.5mm solid var(--blue); background:var(--soft); }
.ref { margin:0 0 1.2mm; font-size:9.4pt; padding-left:7mm; text-indent:-7mm; }
.ref b { color:var(--blue); display:inline-block; width:7mm; text-indent:0; }
.ph { color:var(--grey); }
.foot { position:absolute; left:17mm; right:17mm; bottom:6mm; font-size:7.6pt; color:var(--grey);
  display:flex; justify-content:space-between; border-top:0.2mm solid #c3d4e2; padding-top:1.5mm; }
@page { size:A4; margin:0; }
@media print { html { background:#fff; } .page { margin:0; page-break-after:always; break-after:page; } .page:last-child { page-break-after:auto; break-after:auto; } }
"""


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\[(R\d+)\]", r'<span class="cite">[\1]</span>', s)
    return re.sub(r"(?<=\d) (?=\d)", "&nbsp;", s)


def render_page(lines, number, total):
    out, bullets, table = [], [], []

    def flush():
        nonlocal bullets, table
        if bullets:
            out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in bullets) + "</ul>")
            bullets = []
        if table:
            rows = []
            for i, (is_total, cells) in enumerate(table):
                tag = "th" if i == 0 else "td"
                tds = "".join(f'<{tag}{" class=n" if j == len(cells) - 1 else ""}>{inline(c)}</{tag}>'
                              for j, c in enumerate(cells))
                rows.append(f'<tr{" class=total" if is_total else ""}>{tds}</tr>')
            out.append("<table>" + "".join(rows) + "</table>")
            table = []

    for l in lines:
        if l.startswith("|"):
            if bullets:
                flush()
            tot = l.startswith("|=")
            table.append((tot, [c.strip() for c in l.lstrip("|=").split("|")]))
            continue
        if l.startswith("- "):
            if table:
                flush()
            bullets.append(l[2:])
            continue
        flush()
        if l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("sub:"):
            out.append(f'<p class="sub">{inline(l[4:].strip())}</p>')
        elif l.startswith("meta:"):
            out.append(f'<p class="meta">{inline(l[5:].strip().replace(" | ", "  |  "))}</p>')
        elif l.startswith(">"):
            out.append(f'<p class="notice"><b>Invented material.</b> {inline(l[1:].strip().removeprefix("Invented material."))}</p>')
        elif re.match(r"R\d+:", l):
            k, rest = l.split(":", 1)
            rest = rest.strip()
            ph = "Placeholder, to be replaced by the applicant after reading the source."
            if rest.startswith(ph):
                rest = f'<span class="ph"><i>{ph}</i></span>' + html.escape(rest[len(ph):])
            else:
                rest = html.escape(rest)
            out.append(f'<p class="ref"><b>{k}</b>{rest}</p>')
        else:
            out.append(f"<p>{inline(l)}</p>")
    flush()
    foot = (f'<div class="foot"><span>Proposal to Call 2027:1 (invented call, invented funder)</span>'
            f'<span>Page {number} of {total}</span></div>')
    return f'<section class="page" id="page-{number}">' + "\n".join(out) + foot + "</section>"


def build_html():
    lines = [l.rstrip() for l in (HERE / "proposal.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    pages, cur = [], []
    for l in lines:
        if l == "=== page ===":
            pages.append(cur)
            cur = []
        else:
            cur.append(l)
    pages.append(cur)
    title = next(l[2:] for l in lines if l.startswith("# "))
    body = "\n".join(render_page(p, i + 1, len(pages)) for i, p in enumerate(pages))
    doc = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
           f'<meta name="viewport" content="width=device-width, initial-scale=1">'
           f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>\n{body}\n</body></html>\n")
    (HERE / "proposal.html").write_text(doc, encoding="utf-8")
    return len(pages)


def render_outputs(n_pages):
    from playwright.sync_api import sync_playwright
    url = (HERE / "proposal.html").as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch()
        try:
            pg = b.new_page(viewport={"width": 900, "height": 1200}, device_scale_factor=1)
            pg.goto(url)
            pg.wait_for_load_state("load")
            over = pg.evaluate("[...document.querySelectorAll('.page')].map(e => e.scrollHeight - e.clientHeight)")
            pg.pdf(path=str(HERE / "proposal.pdf"), prefer_css_page_size=True, print_background=True)
            # page 1 as an image, about 1200 px wide: 210 mm = 793.7 css px, scale 1.512
            pg2 = b.new_page(viewport={"width": 900, "height": 1200}, device_scale_factor=1200 / 793.7)
            pg2.goto(url)
            pg2.locator("#page-1").screenshot(path=str(HERE / "page-1.png"))
        finally:
            b.close()
    return over


def main():
    n = build_html()
    print(f"proposal.html written ({n} page blocks)")
    over = render_outputs(n)
    print("overflow per page (px, 0 or less is fine):", over)
    if any(o > 1 for o in over):
        print("FAILED: a page block overflows")
        return 1
    print("proposal.pdf and page-1.png written")
    r = subprocess.run([sys.executable, str(HERE / "check.py"), "--pdf", str(HERE / "proposal.pdf")])
    if r.returncode:
        return r.returncode
    return subprocess.run([sys.executable, str(HERE / "check.py"), "--selftest"]).returncode


if __name__ == "__main__":
    sys.exit(main())
