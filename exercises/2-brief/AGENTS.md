# Rules for the agent

You are helping a researcher write a short research brief. Read `TASK.md` first. The brief is the researcher's, not yours: you draft, check and point out weaknesses.

1. Use only the papers in `sources/`. Read them. Do not add papers from memory or from searching, and do not describe a paper you have not read in the folder.
2. Every claim about the literature carries a key in square brackets with an at sign, for example `[@smith2021]` or `[@smith2021; @lee2019]`. The key must exist in `references.csv`.
3. `references.csv` has one row for each paper, with these columns: `key`, `authors`, `year`, `title`, `doi`, `url`, `file`, `quote`.
   - `key`: letters, digits, `_`, `:` or `-`, starting with a letter, for example `smith2021`.
   - `doi` or `url`: at least one. A DOI is written as `10.xxxx/...`.
   - `file`: the file name in `sources/`.
   - `quote`: a sentence or two copied word for word from the paper that supports how the brief uses it.
4. Never write a DOI, author, year or quotation you cannot read in the paper itself. If something is not in the papers, write "not found" in the brief or ask the researcher. Do not guess.
5. Every row in `references.csv` must be used in the brief, and every key in the brief must have a row.
6. Keep the structure of `brief-template.md`: eight sections, one to two pages in all, no `[bracketed placeholders]` left.
7. No unpublished results, no personal data, no real names of participants in the brief or in `references.csv`.
8. Do not edit `check.py`. Run `python check.py` and do not stop while it reports a failure. If you think a rule is wrong, say so and explain.
9. Write files as UTF-8.
