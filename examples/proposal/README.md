# Invented call and proposal

Everything here is invented for an exercise: the funder (NFIMR), the call, the budget and the proposal. The six references are placeholders that a person must replace after reading the sources.

- `call.md`: the call, with eight numbered requirements.
- `proposal.txt`: the proposal in plain text (the source). `=== page ===` marks the page break.
- `build.py`: builds `proposal.html`, `proposal.pdf` and `page-1.png`, then runs the check and its selftest.
- `check.py`: checks the proposal against the call. It exits 1 on a failure. Placeholder references are reported as OPEN and never fail.

## Commands

Rebuild everything (needs Python 3 and Playwright with Chromium):

    python build.py

Check only, and prove that the check can fail:

    python check.py --pdf proposal.pdf
    python check.py --selftest

## What the check cannot judge

It counts and matches text. It cannot tell whether a cited reference supports the sentence, whether a sentence is a claim about earlier work, whether the budget is reasonable, or whether the science is sound. A person must also replace the placeholder references.
