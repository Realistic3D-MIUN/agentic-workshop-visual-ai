# Exercise 2: Write a research brief you can defend

You write a one to two page research brief on a question of your own, built on papers you have actually read, with an agent that must show where every claim comes from. This kit contains no data; the content is yours. Only the papers you put in `sources/` count.

## Goal

A brief, `brief.md`, with the eight sections of `brief-template.md`, and a table, `references.csv`, in which every claim about the literature can be traced to a key, a paper in `sources/` and a quotation from it.

## Before you start

1. Choose a question you care about, in your own field.
2. Put 3 to 8 papers you have read in `sources/` (see `sources/README.md`). A text copy beside each PDF lets the check confirm the quotations; `sources/README.md` says how to make one, also with the agent's help.
3. Write two or three lines about your question and why you care, in your first message to the agent. Do not paste anything unpublished or personal.

## What done means

`python check.py` prints no FAIL line and exits with code 0. It checks that:

- every `[@key]` in `brief.md` has a row in `references.csv`, and every row is used;
- each row has authors, year, title, a DOI or URL in the right shape, a file in `sources/` (a plain file name, `.pdf`, `.txt` or `.md`) and a quotation;
- each quotation is found word for word in the text copy of its source (a warning, not a failure, if only a PDF exists);
- all eight sections are there and filled, the length is 250 to 1000 words (headings and `[@key]` are not counted), and no `[bracketed placeholder]` is left;
- every paragraph under "What is known" carries a key.

`python check.py --online` also asks doi.org whether each DOI exists. It needs internet.

The check cannot tell whether the brief is any good, or whether a quotation really supports the claim. That is your job: read each quotation next to the sentence that cites it.

## First request to copy

Open your agent in your copy of this folder and send:

> Read AGENTS.md, TASK.md and brief-template.md, then read every paper in sources/. My question is: [your question, one or two sentences]. First tell me what each paper says that bears on my question, with a quotation for each. Do not write the brief yet. When I agree, write brief.md and references.csv, and run `python check.py` until it passes. If something is not in the papers, say "not found".

## Levels

**First time.** Get a brief that passes the check. Then read it as a sceptic: choose three claims and look each one up in the paper. Note any quotation that does not really support the claim, even if the check passes.

**Comfortable.** As above, and also:

- ask the agent to list what in the brief is not supported by the papers (opinion, inference, your idea) and mark it as such;
- ask it for the three strongest objections a reviewer in your field would raise, and change the brief or the sources in response;
- add a paper you read after the first draft and update the brief and the table.

**Experienced.** As above, and also:

- a second agent, started fresh with only `brief.md`, `references.csv` and `sources/`, acts as a sceptical reviewer: it must try to find claims the sources do not support, and report them with the claim, the key and why. The first agent responds, and you decide;
- extend the result into an outline of a proposal (aims, work packages, risks, what is needed), keeping the rule that every claim about the literature carries a key;
- keep `check.py` running whenever a file changes, for example as a git hook or in CI.
