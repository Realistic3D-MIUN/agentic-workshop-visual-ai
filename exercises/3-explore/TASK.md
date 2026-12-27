# Exercise 3: Make your results explorable

`data/results.csv` is a benchmark of four fictional depth-estimation methods. **All data here is synthetic.** The methods, scenes and numbers are made up and do not describe any real method or sensor.

Each row is one run: a method, in a scene, at a distance, under a lighting condition, with a repeat number. It reports `rmse_mm` (error, lower is better), `coverage` (share of pixels with a depth, higher is better) and `runtime_ms`. The columns `run_id` and `session` identify the run and the recording session.

Your job is to have an agent turn this table into something a colleague can explore, and to find out what the table says.

## Goal

- `out/explore.html`: one HTML page, working offline, in which a reader can explore the data by method, scene, distance and lighting, and in which each point or bar can be traced to the rows (with `run_id`) behind it.
- `out/findings.md`: three findings, each stated in a sentence, with the filter that shows it and the number.
- `out/findings.csv`: the same findings in a table the check can recompute.

## What done means

`python check.py` prints no FAIL line and exits with code 0.

`out/findings.csv` has these columns, with one row per finding and at least three rows:

| Column | Meaning |
| --- | --- |
| `finding` | A short id, for example `F1` |
| `method`, `scene`, `distance`, `lighting` | The filter, using values as they are in the data. Empty means all. `distance` is a number, such as `2` or `0.5` |
| `statistic` | One of `n_runs`, `mean_rmse_mm`, `median_rmse_mm`, `min_rmse_mm`, `max_rmse_mm`, `mean_coverage`, `mean_runtime_ms` |
| `value` | The number, rounded to at most two decimals |

`findings.csv` has no column for `session` or `repeat`, or for any other column of the data that is not in the table above. A finding about a particular session or repeat is therefore given by the scene, distance and lighting that single it out, and explained in `findings.md`.

The check recomputes each value from the data and compares. It also checks that the page exists, makes no requests to the internet, is one file (its script and style are inside it, not beside it) and contains the `run_id` of the runs. It does not judge whether a finding is interesting or whether the page is good to use: open the page and try it.

A good finding is one a colleague would act on or be surprised by, and says how many runs it rests on. Look for what the averages hide.

## First request to copy

Open your agent in your copy of this folder and send:

> Read AGENTS.md and TASK.md. Then look at data/results.csv and tell me what is in it: how many runs, how they are spread over methods, scenes, distances and lighting, and anything that looks odd. Do not draw anything yet. After that, build out/explore.html, out/findings.md and out/findings.csv as described in TASK.md, and keep running `python check.py` until it passes.

## Levels

**First time.** Get a page that shows the data, filters it, and lets you reach the rows behind a point. Get three findings that pass the check. Then try one of your own: choose a claim you would make from the average of each method, and ask whether the page supports it.

**Comfortable.** Everything above, and also:

- the page shows how many runs stand behind each number, and makes unbalanced groups visible;
- you ask the agent for a finding you do not believe, and test it by filtering the page yourself until you can see the rows;
- a README in `out/` tells a colleague how to open and use the page in five lines.

**Experienced.** Everything above, and also:

- more than one agent, for example one that builds the page and one that tries to find a finding that the first page hides or gets wrong;
- the page and the findings are rebuilt by one command when `data/results.csv` changes, and the check runs on every change, for example in CI;
- a second data file in the same format that you add yourself, and the page handles it without code changes.
