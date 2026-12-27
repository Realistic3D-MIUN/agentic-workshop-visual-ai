# Rules for an agent in this repository

This is the folder of a workshop on working with AI agents in research. People clone it, copy one exercise kit out of it and work on the copy with an agent of their own. Find out which of the three situations below you are in before you change anything.

## You were opened in a copy of one kit

The folder has a `TASK.md` and a `check.py`. Follow the `AGENTS.md` of that kit, not this file.

## You were asked to add something to `shared/`

Follow [shared/README.md](shared/README.md). Change nothing outside the new folder under `shared/`.

## You were asked to maintain the repository

1. The repository is public. Never add personal data, unpublished results, a password or a key. All data here is synthetic and must stay so.
2. A kit is a contract. Do not change a file under `exercises/*/inbox/` or `exercises/*/data/`: the checks compare them byte for byte, and `check_all.py` knows their fingerprints. A change to a kit's data, task or check is a new version of the exercise: make it only when the person asks for it, update the fingerprints in `check_all.py` with it, and say in your report that the facilitator's notes, which are kept with the talk and not here, must follow.
3. A kit is a place to start, with nothing hidden in it: each `TASK.md` says what its data holds. Keep that description true when the data changes. Do not put a finished `out/` or `tool/` folder in a kit.
4. The folders under `examples/` are records of what one agent made from one request. Do not improve them. A repair that the person asks for is marked in the file as added afterwards, and named in [examples/README.md](examples/README.md).
5. Run `python check_all.py` before you say that you are done, and do not weaken it to make it pass.
6. The talk *Open the folder* quotes this repository: file names, the number of tests, the first requests, the times. When you change one of those, say so in your report, so that the slides can follow.
7. Write plain English in UTF-8, and keep the wording of the kits consistent: a kit, a check, a task, a level.
