"""Fails if a number in report.html no longer matches data.json, if prose holds an
unchecked number, or if a figure was drawn from other data. Run: python test_report.py"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent
data = json.loads((HERE / "data.json").read_text())
html = (HERE / "report.html").read_text(encoding="utf-8")

spans = re.findall(r'<span data-key="([^"]+)">([^<]*)</span>', html)
problems = []
for key, text in spans:
    if key not in data["numbers"]:
        problems.append(f"unknown key {key!r}"); continue
    e = data["numbers"][key]
    want = format(e["value"], e["fmt"])
    if text != want:
        problems.append(f"{key}: report says {text}, data says {want}")

# prose outside the checked spans must hold no digits at all
body = re.sub(r"<svg.*?</svg>", "", html, flags=re.S)
body = re.sub(r"<style.*?</style>|<head.*?</head>", "", body, flags=re.S)
body = re.sub(r'<span data-key="[^"]*">[^<]*</span>', "", body)
class P(HTMLParser):
    def __init__(s): super().__init__(); s.stack = []; s.bad = []
    def handle_starttag(s, t, a): s.stack.append(t)
    def handle_endtag(s, t):
        if t in s.stack: s.stack.pop()
    def handle_data(s, d):
        if any(t in s.stack for t in ("p", "li", "td", "th", "figcaption")) and re.search(r"\d", d):
            s.bad.append(d.strip()[:50])
p = P(); p.feed(body)
for b in p.bad:
    problems.append(f"unchecked number in prose: {b!r}")

hashes = set(re.findall(r'data-source-hash="([^"]+)"', html))
if hashes != {data["hash"]}:
    problems.append(f"figure data hash {hashes} != data hash {data['hash']}")
if len(re.findall(r"<svg", html)) < 2:
    problems.append("expected 2 figures")
if not spans:
    problems.append("no checked numbers found")

if problems:
    print("FAIL"); [print(" -", x) for x in problems]; sys.exit(1)
print(f"OK: {len(spans)} numbers checked ({len(set(k for k,_ in spans))} distinct keys), "
      f"{len(hashes)} figure hash match, no unchecked digits in prose")
