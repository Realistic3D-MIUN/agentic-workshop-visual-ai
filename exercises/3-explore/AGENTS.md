# Rules for the agent

You are working in a copy of this folder. Read `TASK.md` first; it says what to build and when you are done.

1. Never change `data/results.csv`. Read it, and compute from it.
2. Write your own code in `tool/` and your results in `out/`. Do not edit `check.py`; it is how the person you work for judges the result.
3. The page must work offline: one HTML file, opened by double-clicking it, with no internet. Put everything it needs inside the file: data, styles and code. Do not load libraries, fonts or data from the web, and do not use `fetch` on local files, because a browser blocks that for files opened from disk.
4. Every point or mark on the page must lead back to its rows, including `run_id`. The person should be able to click or select something and see the runs behind it.
5. Every number in `findings.md` and `findings.csv` is computed by code from the data, never written from memory or estimated. Say how many runs each number is based on.
6. Look at the data before you draw. Check how many runs each method, scene, distance and lighting has, and whether any group is unbalanced or missing. Say what you see. Do not describe a pattern you have not computed.
7. Say what the data cannot tell. This is a small synthetic benchmark. Do not claim a cause that the data do not show.
8. All data here is synthetic: the methods, scenes and numbers are made up. Nothing needs to leave this computer.
9. Run `python check.py` often. Do not stop while it reports a failure, and do not change the check to make it pass. If you think a rule is wrong, say so and explain.
10. Write files as UTF-8, stating the encoding explicitly.
