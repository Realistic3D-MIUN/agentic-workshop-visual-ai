# Exercise 1: Build a tool that saves you an afternoon

The `inbox/` folder holds 14 small measurement files from fictional depth-camera sessions. They were exported by different people with different habits, so they do not look alike. **All data here is synthetic.** None of it comes from a real sensor or person.

Every file compares a reference distance with the depth the camera reported, for several samples. Your job is to have an agent build a small tool that reads all of them and produces one clean table.

## Goal

One command, for example `python tool/tidy.py`, turns everything in `inbox/` into:

- `out/tidy.csv`: one table with all usable rows;
- `out/log.txt`: a short log of what was changed, what was left out and what was refused, and why.

Running it twice gives the same result.

## What done means

`python check.py` prints only PASS lines and exits with code 0.

The table `out/tidy.csv` is UTF-8, comma separated, with a dot as decimal mark, and has exactly these columns in this order:

| Column | Meaning |
| --- | --- |
| `source_file` | File name in `inbox/` the row came from |
| `date` | Date of the session, as `YYYY-MM-DD` |
| `sensor` | One name for each physical sensor, the same in every row from that sensor |
| `sample` | Sample number as it is in the file |
| `true_mm` | Reference distance in millimetres |
| `measured_mm` | Reported depth in millimetres |
| `error_mm` | `measured_mm - true_mm` |

Rules:

- A row with a missing reference or measured value is left out, and the log says which file it happened in.
- The same session must not appear twice. If two files hold the same data, keep one and name both in the log.
- A file whose unit cannot be determined from its content is refused: no rows in the table, and a line in the log.
- Never change `inbox/`. The check compares the files byte for byte.

## First request to copy

Open your agent in your copy of this folder and send:

> Read AGENTS.md and TASK.md. Then look at every file in inbox/ and describe to me how they differ, before you write any code. After that, build the tool described in TASK.md and keep running `python check.py` until it passes. Ask me if a unit cannot be determined.

## Levels

**First time.** Understand the files and get a table. Let the agent describe the mess first, read its description and compare it with two or three files yourself. Then let it build the tool. When the check passes, read `out/log.txt` and ask yourself whether you agree with every decision in it.

**Comfortable.** Everything above, and also:

- the agent writes tests of its own for the parts that are easy to get wrong (units, dates, separators);
- you add a new file of your own to `inbox/` in yet another format, and the tool handles it, or refuses it and says why, without code changes;
- the log is something you would be happy to send a colleague.

**Experienced.** Everything above, and also:

- more than one agent, each with a role you choose, for example one that writes the tool and one that tries to break it with new messy files;
- a watcher or a small interface, so that a new file in `inbox/` is processed when it arrives;
- the checks run automatically in CI, for example on every push.

`check.py` does not run your tool. It reads only what the tool left in `out/`. So run the tool twice yourself and compare the two results, to be sure that it gives the same table both times.

Note that `check.py` only sees `out/` and `inbox/`. Whatever else you build is judged by you.
