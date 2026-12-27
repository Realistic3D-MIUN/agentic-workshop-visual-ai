# Exercise 1: Build a tool that saves you an afternoon

The `inbox/` folder holds 14 small measurement files from fictional depth-camera sessions. They were exported by different people with different habits, so they do not look alike. **All data here is synthetic.** None of it comes from a real sensor or person.

Every file compares a reference distance with the depth the camera reported, for several samples. Your job is to have an agent build a small tool that reads all of them and produces one clean table.

## What is in `inbox/`

Nothing in the files is hidden from you. This is what they hold, and what the tool has to handle:

- **Three sensors.** Every file has a `# serial:` line, and the serial identifies the sensor: `LD2-0071` is the Lumo D2, `AS-0412` the Aster-S and `K3-1180` the Kestrel 3. The `# sensor:` line spells the names in several ways (`LUMO D2`, `LumoD2`, `Aster S`, `KESTREL3`), and the Aster-S is also called `AS-100`.
- **Dates in seven forms**: `2024-03-07`, `19.03.2024`, `16/04/2024`, `12 March 2024`, `26 Mar 2024`, `March 21, 2024` and `Apr 18, 2024`. Where a date is written with numbers and dots or slashes, the day comes first.
- **Commas or semicolons** between the columns. One file, `K3 session 09.04.csv`, writes its decimals with a comma.
- **Millimetres or metres.** The unit is in a `# unit:` line, or in the names of the columns (`true_mm`, `reference_m`, `true [m]`). `Aster_S_0425.csv` has metres in one column and millimetres in the other (`ref_m`, `meas_mm`), and begins with a byte order mark and has Windows line endings.
- **Different names for the same column.** The first column is the sample number (`sample`, `i`, `n` or `id`), the second the reference distance (`ref`, `true`, `true_mm`, `ref_m`, `reference_m`, `reference [m]`, `true [m]`) and the third the measured depth (`meas`, `measured`, `meas_mm`, `depth_m`, `depth [m]`, `measured [m]`). The date of the session is in a `# date:` line. `Lumo_D2_2024-04-18.csv` has two columns more (`temp_c`, `notes`), which the table does not use, and one file has a `# operator:` line.
- **One file without a unit.** `k3_close_range.csv` states no unit anywhere, and its values (20 to 160) do not settle it. The tool refuses it.
- **One file twice.** `LD2_190324 copy.txt` is a copy of `LD2_190324.txt`, byte for byte.
- **Missing values.** `Kestrel3_a.csv` has three rows whose measured value is empty, `NA` or `-`.

Read like this, the 14 files give a table of 102 rows.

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

**First time.** Understand the files and get a table. Let the agent describe the files first, and compare its description with the list above and with two or three files yourself. Then let it build the tool. When the check passes, read `out/log.txt` and ask yourself whether you agree with every decision in it.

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
