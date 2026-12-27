# Rules for the agent

You are working in a copy of this folder. Read `TASK.md` first; it says what to build and when you are done.

1. Never change, move, rename or delete anything in `inbox/`. Work on copies or read the files in place.
2. Write your own code in `tool/` and your results in `out/`. Do not edit `check.py`; it is how the person you work for judges the result.
3. Use only the Python standard library unless the person tells you otherwise.
4. Read the files before you write code. Look at every file, not only the first few. They differ from each other.
5. If a unit, a date or a sensor name cannot be determined from the content of a file, do not guess. Leave that file out of the table and say why in `out/log.txt`. Ask the person if they are there.
6. Do not invent values. A row with a missing value is not repaired; it is left out and logged.
7. Write down your assumptions. Put each in `out/log.txt` on a line that starts with `assumption:`.
8. All data here is synthetic. There is no personal data in it, and nothing needs to leave this computer.
9. Run `python check.py` often. Do not stop while it reports a failure, and do not change the check to make it pass. If you think a rule in the check is wrong, say so and explain.
10. Keep files in UTF-8 and write them with the encoding stated explicitly.
