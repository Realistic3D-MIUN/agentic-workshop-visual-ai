#!/usr/bin/env python3
"""Check for exercise 2. Standard library only.

Usage:
    python check.py             checks brief.md and references.csv
    python check.py --online    also asks doi.org whether each DOI exists

It prints PASS, FAIL or WARN per rule. Exit code 0 if nothing failed
(warnings do not fail), else 1. It cannot tell whether a claim is true,
only that the evidence you point to is there. You still read the sources.
"""
import csv
import re
import sys
import json
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRIEF = HERE / "brief.md"
REFS = HERE / "references.csv"
SOURCES = HERE / "sources"

SECTIONS = ["question", "why now", "what is known", "gap", "idea",
            "first experiment", "risks", "what a later proposal would need"]
COLUMNS = ["key", "authors", "year", "title", "doi", "url", "file", "quote"]
MIN_SECTION_WORDS = 15
MIN_TOTAL_WORDS = 250
MAX_TOTAL_WORDS = 1000
MIN_ROWS, MAX_ROWS = 3, 8
MIN_QUOTE_WORDS = 6
TEXT_SUFFIXES = (".txt", ".md")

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
    if cond:
        ok(rule)
    else:
        fail(rule, detail)
    return cond


def words(text):
    return re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", text)


def squash(text):
    """Lower case, one kind of quote and dash, hyphenation at line ends removed."""
    text = re.sub(r"-\s*\n\s*", "", text)
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'),
                 ("\u2013", "-"), ("\u2014", "-"), ("\u00a0", " "), ("\ufb01", "fi"), ("\ufb02", "fl")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text).strip().lower()


def read_text(p):
    return p.read_text(encoding="utf-8-sig", errors="replace")


def parse_brief(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    sections, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^#{2,3}\s+(?:\d+[.)]?\s*)?(.+?)\s*#*\s*$", line)
        if m:
            cur = m.group(1).strip().lower()
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line)
    return text, {k: "\n".join(v).strip() for k, v in sections.items()}


def citation_keys(text):
    keys = []
    for group in re.findall(r"\[([^\]]*@[^\]]*)\]", text):
        for k in re.findall(r"@([A-Za-z0-9_][\w:.\-]*)", group):
            keys.append(k.rstrip(".:-"))
    return keys


def doi_of(value):
    v = value.strip()
    v = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", v, flags=re.I)
    return v


def file_problem(name):
    """None if `name` is a usable file in sources/, else a short reason."""
    if not name:
        return "no file named"
    if re.search(r"[\/:]", name) or name in (".", "..") or name != Path(name).name:
        return "must be a plain file name inside sources/, without folders"
    if name.lower() == "readme.md":
        return "README.md is not a source"
    if Path(name).suffix.lower() not in (".pdf",) + TEXT_SUFFIXES:
        return "must be a .pdf, .txt or .md file"
    p = SOURCES / name
    if not p.is_file():
        return "does not exist in sources/"
    if p.suffix.lower() == ".pdf":
        try:
            with open(p, "rb") as f:
                if not f.read(1024).lstrip().startswith(b"%PDF"):
                    return "is not a real PDF (it does not begin with %PDF)"
        except OSError:
            return "cannot be read"
    return None


def find_text_file(name):
    if not name:
        return None, "no file named"
    p = (SOURCES / name)
    try:
        p.resolve().relative_to(SOURCES.resolve())
    except ValueError:
        return None, "file must be inside sources/"
    if not p.is_file():
        return None, f"sources/{name} does not exist"
    if p.suffix.lower() in TEXT_SUFFIXES:
        return p, ""
    for suf in TEXT_SUFFIXES:
        q = p.with_suffix(suf)
        if q.is_file():
            return q, ""
    return None, "no text version"


def quote_fragments(q):
    parts = re.split(r"\[\s*(?:\.\.\.|\u2026)\s*\]|\.\.\.|\u2026", q)
    return [(squash(x).strip(" .,;:\"'"), len(words(x))) for x in parts if x.strip()]


def main(online):
    # ---- files exist
    have_brief = check(BRIEF.is_file(), "brief.md exists",
                       "Not found. Copy brief-template.md to brief.md and fill it in.")
    have_refs = check(REFS.is_file(), "references.csv exists",
                      "Not found. It needs the columns: " + ", ".join(COLUMNS))
    if not have_refs:
        return

    # ---- references.csv
    try:
        with open(REFS, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            header = reader.fieldnames or []
            rows = list(reader)
    except (UnicodeDecodeError, csv.Error) as e:
        fail("references.csv is readable UTF-8 CSV", str(e))
        return
    miss = [c for c in COLUMNS if c not in header]
    if not check(not miss, "references.csv has the columns " + ", ".join(COLUMNS),
                 "missing columns: " + ", ".join(miss) + f"  (found: {', '.join(header) or 'none'})"):
        return
    check(MIN_ROWS <= len(rows) <= MAX_ROWS,
          f"references.csv has {MIN_ROWS} to {MAX_ROWS} rows",
          f"it has {len(rows)}. Use {MIN_ROWS} to {MAX_ROWS} papers you have actually read.")

    keys = [(r.get("key") or "").strip() for r in rows]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    nonascii = [k for k in keys if not k.isascii()]
    if nonascii:
        fail("every key uses only the letters a-z, digits, _ : - (no accented or other non-English letters)",
             "change: " + ", ".join(repr(k) for k in nonascii) + ", here and in brief.md")
    else:
        check(not dup and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_:\-]*", k) for k in keys),
              "every key is unique and made of letters, digits, _ : -",
              ("duplicate: " + ", ".join(dup)) if dup else "check the keys: " + ", ".join(repr(k) for k in keys))

    problems = []
    for r in rows:
        k = (r.get("key") or "?").strip()
        for c in ("authors", "title", "file", "quote"):
            if not (r.get(c) or "").strip():
                problems.append(f"{k}: '{c}' is empty")
        y = (r.get("year") or "").strip()
        if not (re.fullmatch(r"\d{4}", y) and 1900 <= int(y) <= 2100):
            problems.append(f"{k}: year '{y}' is not a four-digit year")
        doi, url = (r.get("doi") or "").strip(), (r.get("url") or "").strip()
        if not doi and not url:
            problems.append(f"{k}: give a doi or a url")
        if doi and not re.fullmatch(r"10\.\d{4,9}/\S+", doi_of(doi)):
            problems.append(f"{k}: doi '{doi}' does not look like 10.xxxx/...")
        if url and not re.match(r"https?://\S+$", url):
            problems.append(f"{k}: url '{url}' should start with http:// or https://")
    check(not problems, "every row has authors, year, title, doi or url, file and quote, in the right shape",
          "\n      ".join(problems[:8]) + (f"\n      and {len(problems) - 8} more" if len(problems) > 8 else ""))

    # ---- sources and quotes
    sources_ok, unverified, bad_quotes = [], [], []
    for r in rows:
        k = (r.get("key") or "?").strip()
        name = (r.get("file") or "").strip()
        q = (r.get("quote") or "").strip()
        fp = file_problem(name)
        if fp:
            sources_ok.append(f"{k}: '{name}' {fp}" if name else f"{k}: no file named")
            continue
        if len(words(q)) < MIN_QUOTE_WORDS:
            bad_quotes.append(f"{k}: quote is shorter than {MIN_QUOTE_WORDS} words")
            continue
        tf, why = find_text_file(name)
        if tf is None:
            unverified.append(f"{k} ({name})")
            continue
        body = squash(read_text(tf))
        frags = quote_fragments(q)
        if any(n < 3 for _, n in frags):
            bad_quotes.append(f"{k}: a piece of the quote between '...' is shorter than 3 words; "
                              "quote longer pieces, or one continuous passage")
            continue
        if not frags or any(fr not in body for fr, _ in frags):
            bad_quotes.append(f"{k}: the quote was not found word for word in {tf.name}")
    check(not sources_ok, "every row's file is a real file in sources/", "\n      ".join(sources_ok))
    check(not bad_quotes, "every quote is long enough and found word for word in the source text",
          "\n      ".join(bad_quotes) + "\n      Quote exactly, copy from the text, and do not paraphrase.")
    if unverified:
        warn("could not verify the quote for: " + ", ".join(unverified),
             "Only a PDF is there. Put a text copy beside it (same name, .txt) or check the quote by hand.")

    # ---- online
    if online:
        for r in rows:
            k = (r.get("key") or "?").strip()
            d = doi_of(r.get("doi") or "")
            if not d:
                continue
            try:
                req = urllib.request.Request(
                    "https://doi.org/api/handles/" + urllib.parse.quote(d, safe="/"),
                    headers={"User-Agent": "exercise-check/1.0"})
                with urllib.request.urlopen(req, timeout=10) as resp:
                    code = json.loads(resp.read().decode("utf-8")).get("responseCode")
                check(code == 1, f"DOI of {k} resolves at doi.org", f"doi.org does not know {d}")
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    fail(f"DOI of {k} resolves at doi.org", f"doi.org does not know {d}")
                else:
                    warn(f"DOI of {k} could not be checked (HTTP {e.code})")
            except Exception as e:  # no network, timeout, bad answer
                warn(f"DOI of {k} could not be checked ({type(e).__name__}); are you online?")

    # ---- brief.md
    if not have_brief:
        return
    raw = read_text(BRIEF)
    text, sections = parse_brief(raw)
    missing = [s for s in SECTIONS if s not in sections]
    check(not missing, "all eight sections are there, each as a heading",
          "missing: " + ", ".join(missing) + ". Keep the headings of brief-template.md.")
    thin = [s for s in SECTIONS if s in sections and len(words(re.sub(r"\[[^\]]*@[^\]]*\]", "", sections[s]))) < MIN_SECTION_WORDS]
    check(not thin, f"every section has at least {MIN_SECTION_WORDS} words", "too short or empty: " + ", ".join(thin))

    body_words = sum(len(words(re.sub(r"\[[^\]]*@[^\]]*\]", "", v))) for v in sections.values())
    check(MIN_TOTAL_WORDS <= body_words <= MAX_TOTAL_WORDS,
          f"length is {MIN_TOTAL_WORDS} to {MAX_TOTAL_WORDS} words (one to two pages)",
          f"it is {body_words} words" + (". Cut it." if body_words > MAX_TOTAL_WORDS else ". Say more."))

    stripped = re.sub(r"\[[^\]\n]*@[^\]\n]*\]", "", text)
    stripped = re.sub(r"\[[^\]\n]*\]\([^)\n]*\)", "", stripped)  # ordinary links
    placeholders = re.findall(r"\[[^\]\n]*\]", stripped)
    todo = re.findall(r"\b(?:TODO|TBD|XXX|lorem ipsum)\b", text, flags=re.I)
    check(not placeholders and not todo, "no [bracketed placeholders] or TODO left",
          "found: " + "; ".join((placeholders + todo)[:4]))

    cited = citation_keys(text)
    known = set(keys)
    unknown = sorted({k for k in cited if k not in known})
    check(not unknown, "every [@key] in the brief exists in references.csv",
          "not in references.csv: " + ", ".join("@" + k for k in unknown))
    check(bool(cited), "the brief cites at least one source", "no [@key] found in brief.md")
    unused = sorted(k for k in known if k and k not in set(cited))
    check(not unused, "every row in references.csv is used in the brief",
          "never cited: " + ", ".join(unused) + ". Cite it or remove the row.")

    known_sec = sections.get("what is known", "")
    paras = [p for p in re.split(r"\n\s*\n|\n(?=\s*(?:[-*]|\d+[.)])\s)", known_sec) if len(words(p)) >= 4]
    nocite = [" ".join(p.split())[:60] + "..." for p in paras if not citation_keys(p)]
    check(not nocite, "every paragraph or item under 'What is known' carries a [@key]",
          "no key in: " + "; ".join(nocite[:3]))

    loose = re.findall(r"\b[A-Z][a-z]+(?: et al\.?| and [A-Z][a-z]+| & [A-Z][a-z]+)?,? \(?(?:19|20)\d\d\)?", stripped)
    if loose:
        warn("author and year written out without a key: " + "; ".join(loose[:3]),
             "A claim about literature should carry [@key], not (Name, year).")
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", stripped):
        warn("the brief seems to contain an email address", "Keep personal data out of the brief.")


try:
    main("--online" in sys.argv[1:])
except Exception as e:  # never show a traceback to a participant
    fail(f"the check itself could not finish: {type(e).__name__}: {e}")

print()
if failed:
    print(f"{failed} rule(s) failed. Fix them and run: python check.py")
    sys.exit(1)
print("All rules pass. Warnings, if any, are for you to read.")
