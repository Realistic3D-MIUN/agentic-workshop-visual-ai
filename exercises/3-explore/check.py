#!/usr/bin/env python3
"""Check for exercise 3. Standard library only.

Usage:  python check.py

It reads data/results.csv (never changes it) and your files in out/:
    out/explore.html   out/findings.csv   out/findings.md
and prints PASS, FAIL, WARN or NOTE per rule. Exit code 0 if nothing failed.
The data in this kit is synthetic. The check recomputes every number in
findings.csv from the data; it does not judge whether a finding is interesting
or whether the page is usable. You do that.
"""
import csv
import hashlib
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "results.csv"
OUT = HERE / "out"
PAGE, FCSV, FMD = OUT / "explore.html", OUT / "findings.csv", OUT / "findings.md"

DATA_SHA = "a215f163d7d8e226ff81b052b99a7eda76b32aec9c4f0324fdb0a2b2165fbe8e"
DATA_COLUMNS = ["run_id", "session", "method", "scene", "distance_m", "lighting",
                "repeat", "rmse_mm", "coverage", "runtime_ms"]
FILTERS = ["method", "scene", "distance", "lighting"]
FCOLS = ["finding"] + FILTERS + ["statistic", "value"]
STATS = {
    "n_runs": None,
    "mean_rmse_mm": "rmse_mm", "median_rmse_mm": "rmse_mm", "min_rmse_mm": "rmse_mm", "max_rmse_mm": "rmse_mm",
    "mean_coverage": "coverage", "mean_runtime_ms": "runtime_ms",
}
MIN_FINDINGS = 3

failed = 0
try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass


def ok(rule):
    print("PASS  " + rule)


def fail(rule, detail=""):
    global failed
    failed += 1
    print("FAIL  " + rule + (f"\n      {detail}" if detail else ""))


def warn(rule, detail=""):
    print("WARN  " + rule + (f"\n      {detail}" if detail else ""))


def check(cond, rule, detail=""):
    ok(rule) if cond else fail(rule, detail)
    return cond


def stat(name, rows):
    if name == "n_runs":
        return float(len(rows))
    col = STATS[name]
    vals = [float(r[col]) for r in rows]
    kind = name.split("_")[0]
    return {"mean": statistics.fmean, "median": statistics.median, "min": min, "max": max}[kind](vals)


def close(a, b):
    return abs(a - b) <= 0.01 + 0.002 * abs(b)


def numbers_in(text):
    return [float(x.replace(",", ".")) for x in re.findall(r"(?<![\w.])\d+(?:[.,]\d+)?", text)]


EXT = r"(?:https?:)?//[^\s\"'<>)\\]+"


def outside_files(html):
    """Addresses the page would load from the internet, and files beside it
    that it needs. A plain <a href> to a web page is not counted."""
    ext, local = [], []
    rx = lambda p: re.compile(p, re.I | re.S)
    for m in rx(r"\b(?:src|srcset)\s*=\s*[\"']?\s*(" + EXT + ")").finditer(html):
        ext.append(m.group(1))
    for tag in rx(r"<link\b[^>]*>").findall(html):
        h = re.search(r"\bhref\s*=\s*[\"']?\s*([^\s\"'>]+)", tag, re.I)
        if not h:
            continue
        if re.match(EXT, h.group(1), re.I):
            ext.append(h.group(1))
        elif re.search(r"stylesheet|preload|import", tag, re.I) and not h.group(1).lower().startswith(("data:", "#")):
            local.append(h.group(1))
    for m in rx(r"@import\s+(?:url\(\s*)?[\"']?\s*([^\s\"')]+)").finditer(html):
        (ext if re.match(EXT, m.group(1), re.I) else local).append(m.group(1))
    for m in rx(r"\burl\(\s*[\"']?\s*(" + EXT + ")").finditer(html):
        ext.append(m.group(1))
    for m in rx(r"\bfetch\s*\(\s*[\"'`]?\s*(" + EXT + ")").finditer(html):
        ext.append(m.group(1))
    for m in rx(r"<script\b[^>]*?\bsrc\s*=\s*[\"']?\s*([^\s\"'>]+)").finditer(html):
        if not re.match(EXT, m.group(1), re.I) and not m.group(1).lower().startswith("data:"):
            local.append(m.group(1))
    return sorted(set(ext)), sorted(set(local))


def main():
    if not DATA.is_file():
        fail("data/results.csv exists", "Not found. Do not move or delete it.")
        return
    raw = DATA.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == DATA_SHA, "data/results.csv is unchanged",
          "The data file differs from the original. Restore it; findings are checked against the original.")
    with open(DATA, encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    if not data or list(data[0].keys()) != DATA_COLUMNS:
        fail("data/results.csv has its original columns")
        return
    values = {c: {r[c] for r in data} for c in ("method", "scene", "lighting")}
    dists = {float(r["distance_m"]) for r in data}
    run_ids = [r["run_id"] for r in data]

    # ---- findings.csv
    if not check(FCSV.is_file(), "out/findings.csv exists",
                 "Not found. Columns: " + ", ".join(FCOLS) + ". An empty filter means all."):
        rows = None
    else:
        with open(FCSV, encoding="utf-8-sig", newline="") as f:
            rd = csv.DictReader(f)
            hdr = rd.fieldnames or []
            rows = list(rd)
        if not check(hdr == FCOLS, "findings.csv has exactly the columns " + ", ".join(FCOLS),
                     "found: " + ", ".join(hdr)):
            rows = None
    if rows is not None:
        check(len(rows) >= MIN_FINDINGS, f"findings.csv has at least {MIN_FINDINGS} findings", f"it has {len(rows)}")
        ids = [r["finding"].strip() for r in rows]
        check(all(ids) and len(set(ids)) == len(ids), "each finding has its own non-empty id",
              "ids: " + ", ".join(repr(i) for i in ids))
        bad, mismatch, empty = [], [], []
        seen = {}
        for r in rows:
            fid = r["finding"].strip() or "(no id)"
            sub = list(data)
            why = None
            for k in FILTERS:
                v = (r[k] or "").strip()
                if not v:
                    continue
                if k == "distance":
                    try:
                        dv = float(v)
                    except ValueError:
                        why = f"distance '{v}' is not a number"
                        break
                    if dv not in dists:
                        why = f"distance '{v}' is not one of the distances in the data"
                        break
                    sub = [x for x in sub if float(x["distance_m"]) == dv]
                else:
                    if v not in values[k]:
                        why = f"{k} '{v}' is not a {k} in the data (check spelling and case)"
                        break
                    sub = [x for x in sub if x[k] == v]
            sname = (r["statistic"] or "").strip()
            if why is None and sname not in STATS:
                why = f"statistic '{sname}' is not one of: {', '.join(STATS)}"
            val = None
            if why is None:
                try:
                    val = float((r["value"] or "").replace(",", "."))
                except ValueError:
                    why = f"value '{r['value']}' is not a number"
            if why:
                bad.append(f"{fid}: {why}")
                continue
            if not sub:
                empty.append(f"{fid}: no run in the data matches that filter")
                continue
            if not close(stat(sname, sub), val):
                mismatch.append(f"{fid}: {sname} = {val:g} does not match the {len(sub)} run(s) that filter selects")
            seen.setdefault((tuple((r[k] or "").strip() for k in FILTERS), sname), []).append(fid)
        check(not bad, "every filter and statistic in findings.csv is valid", "\n      ".join(bad))
        check(not empty, "every filter selects at least one run", "\n      ".join(empty))
        check(not mismatch, "every value in findings.csv is what the data give for its filter",
              "\n      ".join(mismatch) + "\n      Recompute it from data/results.csv. Round to at most two decimals.")
        dups = [v for v in seen.values() if len(v) > 1]
        check(not dups, "no two findings are the same filter and statistic",
              "; ".join(" = ".join(v) for v in dups))
        filtered = sum(1 for r in rows if any((r[k] or "").strip() for k in FILTERS))
        check(filtered >= 2, "at least two findings look at a subset, not at the whole data",
              "A finding about 'all runs' rarely tells anyone anything.")

    # ---- findings.md
    if check(FMD.is_file(), "out/findings.md exists", "Not found."):
        md = FMD.read_text(encoding="utf-8-sig", errors="replace")
        check(len(md.split()) >= 60, "findings.md says something (at least 60 words)", f"{len(md.split())} words")
        if rows:
            absent_ids = [r["finding"].strip() for r in rows if r["finding"].strip() and r["finding"].strip() not in md]
            check(not absent_ids, "findings.md mentions every finding id of findings.csv",
                  "not mentioned: " + ", ".join(absent_ids))
            nums = numbers_in(md)
            lost = []
            for r in rows:
                try:
                    v = float(r["value"].replace(",", "."))
                except (ValueError, AttributeError):
                    continue
                if not any(close(n, v) for n in nums):
                    lost.append(f"{r['finding']} ({r['value']})")
            check(not lost, "findings.md states the number of every finding", "not found in the text: " + ", ".join(lost))

    # ---- the page
    if check(PAGE.is_file(), "out/explore.html exists", "Not found. One HTML file, in out/."):
        html = PAGE.read_text(encoding="utf-8-sig", errors="replace")
        html = re.sub(r"<!--.*?-->", "", html, flags=re.S)  # comments do nothing
        check(len(html) > 2000, "explore.html is more than a stub", f"{len(html)} characters")
        urls, local = outside_files(html)
        calls = re.findall(r"""\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|sendBeacon|importScripts)\b""", html)
        check(not urls, "the page makes no external requests (no http(s) or // addresses)",
              "found: " + ", ".join(urls[:4]) + ". Put everything the page needs inside the file.")
        check(not local, "the page is one file (no script or stylesheet file beside it)",
              "found: " + ", ".join(local[:4]) + ". Put the script and the style inside explore.html.")
        if calls:
            warn("the page uses " + ", ".join(sorted(set(calls))) + ". A page opened from a file cannot read other files.",
                 "If it fetches only local files it will not work offline; embed the data in the page.")
        found = sum(1 for i in run_ids if i in html)
        check(found >= 0.95 * len(run_ids),
              "the page holds the run ids, so points can be traced to rows",
              f"{found} of {len(run_ids)} run_ids found in the file. Embed the data, including run_id, in the page.")
        code = any(s.strip() for s in re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, flags=re.I | re.S))
        check(code or re.search(r"<svg\b", html, flags=re.I) is not None,
              "the page draws something: it has a script with code, or an svg",
              "No script with code and no <svg> was found outside comments.")
        if not code:
            warn("the page has no script, so it cannot be interactive")
        if not re.search(r"<title>\s*\S", html, flags=re.I):
            warn("the page has no <title>")
    # ---- note: what the check cannot see
    print("NOTE  Open out/explore.html yourself: click a point, filter, and see whether you reach its rows.")


try:
    main()
except Exception as e:  # never show a traceback to a participant
    fail(f"the check itself could not finish: {type(e).__name__}: {e}")

print()
if failed:
    print(f"{failed} rule(s) failed. Fix them and run: python check.py")
    sys.exit(1)
print("All rules pass.")
