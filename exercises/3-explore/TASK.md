# Exercise 3: Make your results explorable

`data/results.csv` is a benchmark of four fictional depth-estimation methods. **All data here is synthetic.** The methods, scenes and numbers are made up and do not describe any real method or sensor.

Each row is one run: a method, in a scene, at a distance, under a lighting condition, with a repeat number. It reports `rmse_mm` (error, lower is better), `coverage` (share of pixels with a depth, higher is better) and `runtime_ms`. The columns `run_id` and `session` identify the run and the recording session.

Your job is to have an agent turn this table into something a colleague can explore, and to state three things the table shows, each with its number.

## What is in the data

Nothing in the table is hidden from you. It has 1021 runs: four methods (Halcyon, Quarry, Ridgeline and Tessel), six scenes, five distances (0.5, 1, 2, 3 and 4 m), three lighting conditions (bright, dim and office) and three repeats. A session is one scene under one lighting in one repeat, so there are 54 sessions. Three things in the table matter for how its numbers are read:

- **The table is not complete.** Halcyon, Quarry and Ridgeline have 270 runs each, and Tessel has 211. Most of the runs that Tessel lacks are at 3 and 4 m (it has 28 and 29 runs there, the others 54) and in bright light (58 runs, the others 90).
- **One session stands apart.** In `sess-31` (atrium, office light, repeat 1, 20 runs) the mean error is 75.9 mm, against 12.3 mm in the other two repeats of the same scene and lighting. The largest error in the table, 189.5 mm in run `r0592`, is in that session.
- **The order of the methods changes with the lighting.** Halcyon has the lowest mean error in dim and in office light (9.0 and 10.1 mm), and the highest in bright light (23.8 mm).

An average over a whole method therefore mixes groups of different sizes. That is why the goal below asks for a page in which every number can be traced to the runs behind it.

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

`findings.csv` has no column for `session` or `repeat`, or for any other column of the data that is not in the table above. A finding about a particular session or repeat is therefore given by a statistic over the scene and lighting it belongs to, such as `max_rmse_mm` for the atrium in office light, and explained in `findings.md`.

The check recomputes each value from the data and compares. It also checks that the page exists, makes no requests to the internet, is one file (its script and style are inside it, not beside it) and contains the `run_id` of the runs. It does not judge whether a finding is interesting or whether the page is good to use: open the page and try it.

A finding is a statement about the results that a colleague could act on. It gives the filter that shows it, the number, and how many runs the number rests on. The three points under "What is in the data" may be among yours. The third of them, as an example, is this line in `findings.csv`:

    F1,Halcyon,,,bright,mean_rmse_mm,23.76

and this sentence in `findings.md`: "F1: in bright light Halcyon has a mean error of 23.76 mm over 90 runs, the highest of the four methods."

## First request to copy

Open your agent in your copy of this folder and send:

> Read AGENTS.md and TASK.md. Then look at data/results.csv and tell me what is in it: how many runs, and how they are spread over methods, scenes, distances and lighting. Say whether that agrees with what TASK.md says about the data. Do not draw anything yet. After that, build out/explore.html, out/findings.md and out/findings.csv as described in TASK.md, and keep running `python check.py` until it passes.

## Levels

**First time.** Get a page that shows the data, filters it, and lets you reach the rows behind a point. Get three findings that pass the check. Then try one of your own: choose a claim you would make from the average of each method, and ask whether the page supports it.

**Comfortable.** Everything above, and also:

- the page shows how many runs stand behind each number, and makes unbalanced groups visible;
- you ask the agent for a finding you do not believe, and test it by filtering the page yourself until you can see the rows;
- a README in `out/` tells a colleague how to open and use the page in five lines.

**Experienced.** Everything above, and also:

- more than one agent, for example one that builds the page and one that compares what the page shows with the table, row by row where it matters;
- the page and the findings are rebuilt by one command when `data/results.csv` changes, and the check runs on every change, for example in CI;
- a second data file in the same format that you add yourself, and the page handles it without code changes.
