"""Check that the workshop repository is whole. Run it from anywhere: python check_all.py

It runs the tests of the four examples, confirms that the data files of each exercise kit are byte for byte
what they were when the kit was made (the task, the rules and the check of a kit are not fingerprinted), that
no kit holds results of an earlier run, and that each kit's check starts as it should: on an untouched kit it
fails with a plain message and without a crash. It needs Python 3 and Node.js, and no packages.

    python check_all.py                 run everything
    python check_all.py --fingerprints  print the fingerprints of the kit data, to paste below after a
                                        deliberate change to a kit

Exit code 0 means that everything passed.
"""
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Each example: the folder, the command, and the text its last lines must contain when all is well.
EXAMPLES = [
    ("examples/light-field", ["node", "test.js"], "22 passed, 0 failed"),
    ("examples/capture-planner", ["node", "test.js"], "23 passed, 0 failed"),
    ("examples/report", [sys.executable, "test_report.py"], "OK: 62 numbers checked"),
    ("examples/proposal", [sys.executable, "check.py", "--pdf", "proposal.pdf"], "RESULT: ok"),
    ("examples/proposal", [sys.executable, "check.py", "--selftest"], "selftest: all three faults caught"),
]

# Each kit, and the folder in it whose files must never change.
KITS = [("exercises/1-tool", "inbox"), ("exercises/2-brief", None), ("exercises/3-explore", "data")]

# SHA-256 of every data file in the kits (python check_all.py --fingerprints prints this table).
FINGERPRINTS = {
    "exercises/1-tool/inbox/AS100_session2.csv": "6d3b09281f3090e1880c37136ff8bf91e577ebe7d70134cb4fdc8cc29efd57af",
    "exercises/1-tool/inbox/AS100_session3.txt": "161d4fbf965e5c058d6be0226bffb3baaffe92aa93dad40396222cb1cb29233c",
    "exercises/1-tool/inbox/Aster_S_0425.csv": "4ff6499f3f41d0ff97c759f6e6732e4f5fb7e328dc7b5d52ca9a601c6f06b1d5",
    "exercises/1-tool/inbox/aster_s_run_a.csv": "e3cec96f9122844012e3fbb734c722101ffc73f3157ddd9def21f2b715bd92fc",
    "exercises/1-tool/inbox/AsterS-0321.csv": "fe772b4b2a18932111a8f55d4c588e71a6a98e6299ff864be15ec9d5e34d9f18",
    "exercises/1-tool/inbox/K3 session 09.04.csv": "dea68b10c4dfff2a90d353dddf14ac7cae12925a1f207f5b56ef5dfc5ade9c24",
    "exercises/1-tool/inbox/k3_close_range.csv": "0ea6736e636740e667411d16dfc9304d86a9e01d1115aacb76cd8ac898766faf",
    "exercises/1-tool/inbox/kestrel-3_20240326.csv": "84617c93a435723b39e1645086f4d911eb57a8d2daf67217fcb2212a81d9c0b4",
    "exercises/1-tool/inbox/Kestrel3_a.csv": "d9f544eff969ff882b65d3fd2c4b7cbe6ab9fef17e8bd24212b6a371b6f77b23",
    "exercises/1-tool/inbox/LD2_190324 copy.txt": "03a6034de9f8f5057141c4af333bae5e4244b758f46f662e26fe0050121a0f32",
    "exercises/1-tool/inbox/LD2_190324.txt": "03a6034de9f8f5057141c4af333bae5e4244b758f46f662e26fe0050121a0f32",
    "exercises/1-tool/inbox/Lumo-D2 12Mar24 final.csv": "b52ed18f31f791992eebda1e331393203dec159841cda8adf18706011c360555",
    "exercises/1-tool/inbox/lumo_2024-03-07.csv": "951608c125cb41870fb5d33a7ccbc0e42682b49e6b4c100d6dede4e82199d952",
    "exercises/1-tool/inbox/Lumo_D2_2024-04-18.csv": "47c8b3779ee1af2d23922006dde9d1b9acdd8001a635addcd5a0a63cb542b409",
    "exercises/3-explore/data/results.csv": "a215f163d7d8e226ff81b052b99a7eda76b32aec9c4f0324fdb0a2b2165fbe8e",
}


def fingerprints() -> dict:
    found = {}
    for kit, data in KITS:
        if data:
            for path in sorted((ROOT / kit / data).iterdir()):
                if path.is_file():
                    found[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


def run(folder: Path, command: list) -> tuple:
    try:
        done = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600)
    except FileNotFoundError:
        return None, f"{command[0]} is not installed"
    except subprocess.TimeoutExpired:
        return None, "it did not finish within ten minutes"
    return done.returncode, (done.stdout + done.stderr).strip()


def main() -> int:
    if "--fingerprints" in sys.argv:
        for name, digest in fingerprints().items():
            print(f'    "{name}": "{digest}",')
        return 0

    failed = 0

    def report(ok: bool, what: str, detail: str = "") -> None:
        nonlocal failed
        failed += not ok
        print(("PASS  " if ok else "FAIL  ") + what + (f"\n      {detail}" if detail and not ok else ""))

    for folder, command, expect in EXAMPLES:
        code, output = run(ROOT / folder, command)
        last = output.splitlines()[-1] if output else ""
        name = f"{folder}: {expect}" if code == 0 and expect in output else f"{folder}: {' '.join(command[1:])}"
        report(code == 0 and expect in output, name, f"exit code {code}; last line: {last}")

    found = fingerprints()
    changed = sorted(name for name in set(found) | set(FINGERPRINTS) if found.get(name) != FINGERPRINTS.get(name))
    report(not changed, f"exercises: the {len(FINGERPRINTS)} data files of the kits are unchanged",
           "differs, is new or is missing: " + ", ".join(changed))

    for kit, _ in KITS:
        leftovers = [name for name in ("out", "tool") if (ROOT / kit / name).exists()]
        report(not leftovers, f"{kit}: holds no results of an earlier run",
               "remove " + ", ".join(leftovers) + ": a kit is handed out untouched")
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / "kit"
            shutil.copytree(ROOT / kit, copy, ignore=shutil.ignore_patterns("out", "tool", "__pycache__"))
            code, output = run(copy, [sys.executable, "check.py"])
        plain = code == 1 and "Traceback" not in output and "FAIL" in output
        report(plain, f"{kit}: the check of an untouched kit fails with a plain message",
               f"exit code {code}; last line: {output.splitlines()[-1] if output else ''}")

    print(f"\n{'All checks passed.' if not failed else str(failed) + ' check(s) failed.'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
