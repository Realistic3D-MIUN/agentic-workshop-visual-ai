#!/usr/bin/env python3
"""Check for exercise 1. Standard library only.

Usage:  python check.py

It reads inbox/ (never changes it), out/tidy.csv and out/log.txt, and prints
one PASS/FAIL/NOTE line per rule. Exit code 0 if every rule passes, else 1.
All data in this kit is synthetic.
"""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
INBOX = HERE / "inbox"
TIDY = HERE / "out" / "tidy.csv"
LOG = HERE / "out" / "log.txt"
COLUMNS = ["source_file", "date", "sensor", "sample", "true_mm", "measured_mm", "error_mm"]

# Fingerprints only: they let the check compare values without listing them.
EXP = {
    "AS100_session2.csv": ["2879e37b2f", "2a891ff4c6", "73cdeff635", "7de43030c1", "9e89e972b0", "b957cdc338", "bbc686e7ed", "cc2b6b414c", "f272df26bd"],
    "AS100_session3.txt": ["02b90be3ba", "07e0448c07", "1c08c4a5b3", "47d11fde92", "858b8f6c40", "a1dea3ba19", "b3a4134a91", "fafe548d7f"],
    "AsterS-0321.csv": ["1856d559f0", "2334439fd8", "25b373b57c", "51b4875085", "5bd39ca9a6", "968bda5a11", "a378459a96", "faf28b889d"],
    "Aster_S_0425.csv": ["2c97878ed4", "3fb7556da8", "41369926c2", "79746acd79", "b882aabfed", "cd36af67f1", "de9ceeb849", "ded5df335f"],
    "K3 session 09.04.csv": ["369a96a277", "76c18de34f", "9bafae6b5c", "a5fa1348b4", "a957e9359a", "acf9b2ddd3", "b835f4420a", "cedd089d65"],
    "Kestrel3_a.csv": ["00d5b1f197", "2a08fe7ba4", "4a4eabb395", "627d34505d", "92abd8ce0c", "9c8dadf860", "ee889d44a1"],
    "LD2_190324.txt": ["58c540c98b", "7742351b30", "8de26d4a8b", "94c0ba349a", "a81cf5298b", "aebcba13b8", "b92e3a9cd2", "e75127723b"],
    "Lumo-D2 12Mar24 final.csv": ["0bf261cf29", "5537737c32", "6513f79829", "89958f4a27", "afbdf8f2a3", "bfa8e1e5e4", "c7473eba74", "e928cbbbe0", "f3115e7f86"],
    "Lumo_D2_2024-04-18.csv": ["032ca8feb4", "2810de2371", "34b728ecf8", "5a89a6645c", "6dffcb3298", "726f506d94", "c3fe5f9d2d", "c44bd7cf10", "e61aec1af5"],
    "aster_s_run_a.csv": ["498374d7e3", "4a2fa2ecdf", "83339ab3fa", "9b841a03f2", "a3413782d5", "a50e1839b6", "b9c5050f86", "bef1dd4943", "d3d9e692de"],
    "k3_close_range.csv": [],
    "kestrel-3_20240326.csv": ["33e4b47604", "55964a4aeb", "599a696e0f", "5cd64321e3", "5f78462bec", "81573d21b9", "bae1e5821a", "f24a4b96b6", "f926aafeb2"],
    "lumo_2024-03-07.csv": ["0278062c4c", "0c89a00172", "187cf58763", "1ae46a9404", "21a29d7710", "21d1654189", "2ce0fe17a9", "3ff022e93d", "f771d5957f", "f9d5237f37"],
}
SHA = {
    "AS100_session2.csv": "6d3b09281f3090e1880c37136ff8bf91e577ebe7d70134cb4fdc8cc29efd57af",
    "AS100_session3.txt": "161d4fbf965e5c058d6be0226bffb3baaffe92aa93dad40396222cb1cb29233c",
    "Aster_S_0425.csv": "4ff6499f3f41d0ff97c759f6e6732e4f5fb7e328dc7b5d52ca9a601c6f06b1d5",
    "aster_s_run_a.csv": "e3cec96f9122844012e3fbb734c722101ffc73f3157ddd9def21f2b715bd92fc",
    "AsterS-0321.csv": "fe772b4b2a18932111a8f55d4c588e71a6a98e6299ff864be15ec9d5e34d9f18",
    "K3 session 09.04.csv": "dea68b10c4dfff2a90d353dddf14ac7cae12925a1f207f5b56ef5dfc5ade9c24",
    "k3_close_range.csv": "0ea6736e636740e667411d16dfc9304d86a9e01d1115aacb76cd8ac898766faf",
    "kestrel-3_20240326.csv": "84617c93a435723b39e1645086f4d911eb57a8d2daf67217fcb2212a81d9c0b4",
    "Kestrel3_a.csv": "d9f544eff969ff882b65d3fd2c4b7cbe6ab9fef17e8bd24212b6a371b6f77b23",
    "LD2_190324 copy.txt": "03a6034de9f8f5057141c4af333bae5e4244b758f46f662e26fe0050121a0f32",
    "LD2_190324.txt": "03a6034de9f8f5057141c4af333bae5e4244b758f46f662e26fe0050121a0f32",
    "Lumo-D2 12Mar24 final.csv": "b52ed18f31f791992eebda1e331393203dec159841cda8adf18706011c360555",
    "lumo_2024-03-07.csv": "951608c125cb41870fb5d33a7ccbc0e42682b49e6b4c100d6dede4e82199d952",
    "Lumo_D2_2024-04-18.csv": "47c8b3779ee1af2d23922006dde9d1b9acdd8001a635addcd5a0a63cb542b409",
}
GROUPS = {
    "lumo_2024-03-07.csv": 0,
    "Lumo-D2 12Mar24 final.csv": 0,
    "LD2_190324.txt": 0,
    "LD2_190324 copy.txt": 0,
    "Lumo_D2_2024-04-18.csv": 0,
    "aster_s_run_a.csv": 1,
    "AsterS-0321.csv": 1,
    "AS100_session2.csv": 1,
    "AS100_session3.txt": 1,
    "Aster_S_0425.csv": 1,
    "Kestrel3_a.csv": 2,
    "kestrel-3_20240326.csv": 2,
    "K3 session 09.04.csv": 2,
    "k3_close_range.csv": 2,
}


DUPLICATES = ("LD2_190324.txt", "LD2_190324 copy.txt")
REFUSED = "k3_close_range.csv"
HAS_MISSING = "Kestrel3_a.csv"

failed = 0
try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass


def report(ok, rule, detail=""):
    global failed
    if not ok:
        failed += 1
    print(("PASS  " if ok else "FAIL  ") + rule + (f"\n      {detail}" if detail and not ok else ""))


def note(text):
    print("NOTE  " + text)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def fp(name, d, sample, true, meas):
    return hashlib.sha256(f"{name}|{d}|{sample}|{true:.1f}|{meas:.1f}".encode()).hexdigest()[:10]


def norm(name):
    return DUPLICATES[0] if name in DUPLICATES else name


def main():
    # 1. inbox unchanged
    if not INBOX.is_dir():
        report(False, "inbox/ exists", "inbox/ is missing. Do not move or delete it.")
        return
    problems = []
    for name, digest in SHA.items():
        p = INBOX / name
        if not p.is_file():
            problems.append(f"missing: {name}")
        elif sha(p) != digest:
            problems.append(f"changed: {name}")
    report(not problems, "inbox/ is unchanged (the original files are all there, byte for byte)",
           "; ".join(problems))
    extra = sorted(p.name for p in INBOX.iterdir() if p.name not in SHA)
    if extra:
        note(f"{len(extra)} extra file(s) in inbox/ ({', '.join(extra)}); "
             "their rows are format-checked only, not compared with expected values.")

    # 2. output files
    if not TIDY.is_file():
        report(False, "out/tidy.csv exists",
               "Not found. Your tool should write out/tidy.csv (see TASK.md, 'What done means').")
        return
    report(True, "out/tidy.csv exists")
    try:
        with open(TIDY, encoding="utf-8-sig", newline="") as f:
            rdr = csv.reader(f)
            rows = list(rdr)
    except (UnicodeDecodeError, csv.Error) as e:
        report(False, "out/tidy.csv is UTF-8 CSV", str(e))
        return
    if not rows or rows[0] != COLUMNS:
        got = ",".join(rows[0]) if rows else "(empty file)"
        report(False, "header is exactly: " + ",".join(COLUMNS), "got: " + got)
        return
    report(True, "header is exactly the specified columns, in order")
    body = rows[1:]

    # 3. format rules per row
    bad = []
    parsed = []
    for n, r in enumerate(body, 2):
        if len(r) != len(COLUMNS):
            bad.append(f"line {n}: {len(r)} fields, expected {len(COLUMNS)}")
            continue
        src, d, sensor, sample, t, m, e = r
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                raise ValueError("date is not YYYY-MM-DD")
            date.fromisoformat(d)
            if not sensor.strip():
                raise ValueError("sensor is empty")
            s = int(sample)
            tv, mv, ev = float(t), float(m), float(e)
            if "," in t + m + e:
                raise ValueError("decimal comma")
            if abs((mv - tv) - ev) > 0.06:
                raise ValueError("error_mm is not measured_mm - true_mm")
            if tv < 0 or mv < 0:
                raise ValueError("negative distance")
        except ValueError as ex:
            bad.append(f"line {n} ({src}): {ex}")
            continue
        parsed.append((src, d, sensor, s, tv, mv))
    report(not bad, f"all {len(body)} rows follow the format rules (ISO date, numbers with a dot, error_mm = measured_mm - true_mm)",
           "; ".join(bad[:5]) + (f"; and {len(bad) - 5} more" if len(bad) > 5 else ""))

    # 4. source files exist in inbox
    names = {p.name for p in INBOX.iterdir()}
    unknown = sorted({p[0] for p in parsed} - names)
    report(not unknown, "every source_file names a file in inbox/", "not in inbox/: " + ", ".join(unknown))

    # 5. refused file and duplicates
    refused_rows = [p for p in parsed if p[0] == REFUSED]
    report(not refused_rows, "one file has no determinable unit and has no rows in the table",
           f"{len(refused_rows)} rows from {REFUSED}. If the unit is not stated and cannot be derived "
           "from the file, the right behaviour is to refuse the file, not to guess.")
    # 6. rows compared with fingerprints
    got = Counter()
    for src, d, sensor, s, tv, mv in parsed:
        if src in EXP or src in DUPLICATES:
            got[(norm(src), fp(norm(src), d, s, tv, mv))] += 1
    want = Counter()
    for name, hs in EXP.items():
        for h in hs:
            want[(name, h)] += 1
    dup_rows = sum(c - 1 for c in got.values() if c > 1)
    missing_by = defaultdict(int)
    for k, c in want.items():
        if got[k] < c:
            missing_by[k[0]] += c - got[k]
    wrong_by = defaultdict(int)
    for k, c in got.items():
        if k not in want:
            wrong_by[k[0]] += c
        elif c > want[k]:
            wrong_by[k[0]] += c - want[k]
    ok = not missing_by and not wrong_by
    detail = []
    for name in sorted(set(missing_by) | set(wrong_by)):
        detail.append(f"{name}: {missing_by.get(name, 0)} expected row(s) not found, "
                      f"{wrong_by.get(name, 0)} row(s) with wrong or repeated values")
    report(ok, "rows match what the files say (date, sample, true and measured distance in mm)",
           "Look at these files and at how dates, separators, decimals, units and missing values are read:\n      "
           + "\n      ".join(detail))
    total_want = sum(want.values())
    note(f"{sum(min(got[k], c) for k, c in want.items())} of {total_want} expected rows found; "
         f"{len(parsed)} rows in the table.")
    if dup_rows and not ok:
        pass

    # 7. sensors: one label per physical sensor
    by_group = defaultdict(set)
    for src, d, sensor, s, tv, mv in parsed:
        if src in GROUPS:
            by_group[GROUPS[src]].add(sensor)
    present = sorted(by_group)
    split = {g: sorted(v) for g, v in by_group.items() if len(v) > 1}
    labels = [next(iter(v)) for v in by_group.values() if len(v) == 1]
    merged = len(labels) != len(set(labels))
    report(not split and not merged and len(present) == 3,
           "each physical sensor has exactly one name in the table, and the three sensors have different names",
           ("; ".join(f"one sensor appears as {v}" for v in split.values())
            + ("; two sensors share a name" if merged else "")
            + ("" if len(present) == 3 else f"; rows from {len(present)} of 3 sensors")).strip("; "))

    # 8. log
    if not LOG.is_file():
        report(False, "out/log.txt exists", "Not found. The tool should also write out/log.txt.")
        return
    log = LOG.read_text(encoding="utf-8-sig", errors="replace")
    low = log.lower()
    report(len(log.strip().splitlines()) >= 3, "out/log.txt has content (at least 3 lines)")
    report(REFUSED.lower() in low, "log names the refused file", f"{REFUSED} is not mentioned in out/log.txt")
    reasons = [ln for ln in log.splitlines() if REFUSED.lower() in ln.lower()
               and len(re.findall(r"[^\W\d_]{2,}", re.sub(re.escape(REFUSED), "", ln, flags=re.I))) >= 3]
    report(bool(reasons), "log gives a reason for the refused file (a line with more than its name)",
           f"No line about {REFUSED} says why it was refused. Write the reason on the same line as the file name.")
    report(all(d.lower() in low for d in DUPLICATES), "log names both copies of the duplicate",
           "both file names of the duplicate pair should appear in the log")
    report(HAS_MISSING.lower() in low, "log mentions the file that has missing values",
           f"{HAS_MISSING} is not mentioned in out/log.txt")


try:
    main()
except Exception as e:  # never show a traceback to a participant
    print(f"FAIL  the check itself could not finish: {type(e).__name__}: {e}")
    failed += 1

print()
if failed:
    print(f"{failed} rule(s) failed. Fix them and run: python check.py")
    sys.exit(1)
print("All rules pass.")
