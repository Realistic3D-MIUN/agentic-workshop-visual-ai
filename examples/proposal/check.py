"""Check proposal.txt against call.md.

  python check.py                 check the proposal (exit 1 on any FAIL)
  python check.py --pdf FILE      also count the pages of FILE (requirement 8)
  python check.py --selftest      plant three faults in copies and show that each is caught

Placeholder references are counted and reported as OPEN; they never fail the check.
"""
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLACEHOLDER = "Placeholder, to be replaced by the applicant after reading the source"


def num(text):
    return int(re.sub(r"[\s ]", "", text))


def fmt(n):
    return f"{n:,}".replace(",", " ")


def parse(path):
    """Return (sections, first_page_lines, all_lines). sections: list of (heading, lines)."""
    sections, first_page, all_lines = [], [], []
    page = 1
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line.strip() == "=== page ===":
            page += 1
            continue
        if not line.strip():
            continue
        all_lines.append(line)
        if page == 1:
            first_page.append(line)
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            sections[-1][1].append(line)
    return sections, first_page, all_lines


def call_requirements(call_path):
    text = Path(call_path).read_text(encoding="utf-8")
    block = text.split("## Requirements", 1)[1].split("\n## ", 1)[0]
    return {int(m.group(1)): m.group(2) for m in re.finditer(r"^(\d+)\. (.+)$", block, re.M)}


def plain(line):
    return re.sub(r"^(#|>|-|sub:|meta:)\s*", "", line)


def section(sections, name):
    for h, lines in sections:
        if h == name:
            return lines
    return None


def is_table(line):
    return line.startswith("|")


def table_rows(lines):
    rows = []
    for l in lines:
        if is_table(l):
            total = l.startswith("|=")
            cells = [c.strip() for c in l.lstrip("|=").split("|")]
            rows.append((total, cells))
    return rows


def run(proposal, call, pdf=None):
    """Return a list of (status, id, message). Status is PASS, FAIL, SKIP or OPEN."""
    reqs = call_requirements(call)
    sections, first_page, all_lines = parse(proposal)
    out = []

    def res(n, ok, msg):
        out.append(("PASS" if ok else "FAIL", n, msg))

    def limit(n, pattern):
        return num(re.search(pattern, reqs[n]).group(1))

    headings = [h for h, _ in sections]
    ref_lines = section(sections, "References") or []
    body_lines = [l for h, ls in sections if h != "References" for l in ls if not is_table(l)]
    cited_text = " ".join(body_lines)

    # 1 sections
    want = [s.strip() for s in re.search(r"in this order: (.+?)\.$", reqs[1]).group(1).split(",")]
    res(1, headings == want, f"sections in order: {', '.join(want)}" if headings == want
        else f"sections are {headings}, the call requires {want}")

    # 2 summary words
    mx = limit(2, r"at most (\d+) words")
    n = sum(len(plain(l).split()) for l in section(sections, "Summary") or [])
    res(2, n <= mx, f"Summary has {n} words (limit {mx})")

    # 3 main text words
    mx = limit(3, r"at most (\d+) words")
    head = [l for l in all_lines if not l.startswith("## ") and l not in ref_lines
            and not is_table(l)]
    n = sum(len(plain(l).split()) for l in head) + sum(len(h.split()) for h in headings if h != "References")
    res(3, n <= mx, f"main text has {n} words (limit {mx})")

    # 4 project period
    mx = limit(4, r"N at most (\d+)")
    m = re.search(r"Project period: (\d+) months", "\n".join(all_lines))
    if not m:
        res(4, False, "no 'Project period: N months' found")
    else:
        res(4, int(m.group(1)) <= mx, f"project period {m.group(1)} months (limit {mx})")

    # 5 budget
    ceiling = limit(5, r"at most ([\d ]+) SEK")
    bl = section(sections, "Budget") or []
    rows = table_rows(bl)
    stated = re.search(r"The total requested is (\d[\d ]*\d) SEK", " ".join(l for l in bl if not is_table(l)))
    problems = []
    if not rows or "SEK" not in rows[0][1][-1]:
        problems.append("no cost table with SEK in its header")
    items = [num(c[-1]) for t, c in rows[1:] if not t]
    totals = [num(c[-1]) for t, c in rows[1:] if t]
    s = sum(items)
    if not stated:
        problems.append("the text does not state 'The total requested is N SEK'")
    else:
        st = num(stated.group(1))
        if s != st:
            problems.append(f"table rows add up to {fmt(s)} SEK but the text states {fmt(st)} SEK")
        if st > ceiling:
            problems.append(f"stated total {fmt(st)} SEK is above the ceiling {fmt(ceiling)} SEK")
    if totals and totals[0] != s:
        problems.append(f"table total row says {fmt(totals[0])} SEK but its rows add up to {fmt(s)} SEK")
    if not totals:
        problems.append("table has no total row")
    res(5, not problems, "; ".join(problems) if problems else
        f"table rows add up to {fmt(s)} SEK, as the text states, below the ceiling {fmt(ceiling)} SEK")

    # 6 background sentences cite
    bg = " ".join(section(sections, "Background") or [])
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", bg) if s]
    bad = [s for s in sentences if not re.search(r"\[R\d+\]", s)]
    res(6, bool(sentences) and not bad, f"all {len(sentences)} Background sentences cite a reference"
        if not bad else f"{len(bad)} Background sentence(s) without a reference: " + " / ".join(b[:50] for b in bad))

    # 7 cited vs listed
    cited = set(re.findall(r"\[(R\d+)\]", cited_text))
    listed = set(re.match(r"(R\d+):", l).group(1) for l in ref_lines if re.match(r"R\d+:", l))
    p = [f"{r} is cited but not listed" for r in sorted(cited - listed)]
    p += [f"{r} is listed but not cited" for r in sorted(listed - cited)]
    res(7, not p, "; ".join(p) if p else f"{len(cited)} references cited, all listed, none unused")

    # 8 pages
    if pdf:
        pages = len(re.findall(rb"/Type\s*/Page(?![s\w])", Path(pdf).read_bytes()))
        res(8, pages <= 2, f"{pages} A4 pages in {Path(pdf).name} (limit 2)")
    else:
        out.append(("SKIP", 8, "page count not checked (no --pdf given)"))

    # coverage: every requirement of the call has a check
    missing = sorted(set(reqs) - set(range(1, 9)))
    if missing:
        out.append(("FAIL", 0, f"requirement(s) {missing} of the call have no check in check.py"))

    # own check, not a requirement of the call
    ok = any(l.startswith(">") and "invented" in l.lower() for l in first_page)
    out.append(("PASS" if ok else "FAIL", "own",
                "page 1 states that funder, call and budget are invented" if ok
                else "page 1 lacks the notice that funder, call and budget are invented"))

    # open points
    ph = sum(1 for l in ref_lines if PLACEHOLDER in l)
    if ph:
        out.append(("OPEN", "refs", f"{ph} of {len(listed)} references are placeholders that a person must replace after reading the source"))
    return out


def show(out):
    for st, n, msg in out:
        print(f"{st:5} {('R' + str(n)) if isinstance(n, int) and n else n}: {msg}".replace("R0:", "call:"))
    return not any(s == "FAIL" for s, _, _ in out)


def selftest(proposal, call):
    src = Path(proposal).read_text(encoding="utf-8")
    plants = [
        ("one unmet requirement (project period 30 months)", "Project period: 24 months", "Project period: 30 months", 4),
        ("budget sum (Personnel raised by 10 000 in the table only)", "| Personnel | 780 000", "| Personnel | 790 000", 5),
        ("unlisted reference (R7 cited in Background)", "is still open [R3], [R6].", "is still open [R3], [R7].", 7),
    ]
    all_caught = True
    with tempfile.TemporaryDirectory() as d:
        for label, old, new, req in plants:
            assert src.count(old) == 1, f"plant text not unique: {old}"
            f = Path(d) / "mutant.txt"
            f.write_text(src.replace(old, new), encoding="utf-8")
            out = run(f, call)
            fails = [o for o in out if o[0] == "FAIL"]
            caught = any(o[1] == req for o in fails)
            all_caught &= caught
            print(f"planted {label}:")
            for st, n, msg in fails:
                print(f"  FAIL R{n}: {msg}")
            if not caught:
                print(f"  NOT CAUGHT (expected R{req})")
    print("selftest:", "all three faults caught" if all_caught else "FAILED")
    return all_caught


if __name__ == "__main__":
    prop, call = HERE / "proposal.txt", HERE / "call.md"
    args = sys.argv[1:]
    if "--selftest" in args:
        sys.exit(0 if selftest(prop, call) else 1)
    pdf = args[args.index("--pdf") + 1] if "--pdf" in args else None
    ok = show(run(prop, call, pdf))
    print("RESULT:", "ok (open points remain)" if ok else "FAILED")
    sys.exit(0 if ok else 1)
