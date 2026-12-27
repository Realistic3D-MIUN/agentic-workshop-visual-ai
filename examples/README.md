# What one agent made in an empty folder

Each folder here began empty and was filled by a single AI agent (Claude Sonnet in Claude Code, at medium effort) from the one request below. They were made for the talk *Open the folder*, which shows them. All data is synthetic, and the funder and the call in `proposal/` are invented.

| Folder | Open | Time | Cost at list prices |
| --- | --- | --- | --- |
| `light-field/` | [`index.html`](light-field/index.html) | 18 min | about 15 kronor |
| `report/` | [`report.html`](report/report.html) or [`report.pdf`](report/report.pdf) | 6 min | about 5 kronor |
| `capture-planner/` | [`index.html`](capture-planner/index.html) | 5 min | about 5 kronor |
| `proposal/` | [`proposal.html`](proposal/proposal.html) or [`proposal.pdf`](proposal/proposal.pdf) | 4 min | about 5 kronor |

GitHub shows the source of a web page and does not run it. To try the pages, open them from your own copy of the repository, or from [the repository's web site](https://realistic3d-miun.github.io/agentic-workshop-visual-ai/).

The cost is what the model use would have cost if paid per use; the runs were part of a subscription. Every agent was also told which folder to work in, the size of the window or page, the accent colours, which programs were installed, that it must work without a network, and what to report at the end.

## light-field

> This folder is empty. Build a light field lab for a research group in 3D imaging: one HTML file that runs offline. A synthetic 3D scene is captured by a grid of virtual cameras. I can move the viewpoint, refocus after the capture, change the aperture, and see the epipolar image and the depth estimated from it beside the true depth. Test the geometry against the analytic answer. Look at your own screenshots before you call it done, and make it something we would be proud to show.

Check it with `node test.js` (22 tests). Two things were changed afterwards, by other hands than the agent's. The review corrected one sentence in a caption, "Steeper means nearer", which was backwards. And the page, which the agent built for a window of 1600 x 900 pixels, is now scaled down to fit a smaller window. The added lines are marked in `index.html`.

## report

> This folder is empty. Simulate a small experiment that compares how the depth error of a stereo camera grows with distance for three baselines. Write it up as a two-page research report in which every number and every figure is generated from the data. Add a test that fails if a number in the text no longer matches the data, and show that it can fail. One command must rebuild everything.

Check it with `python test_report.py`. Building it again (`python build.py`) needs Playwright for the PDF. Change a number in `report.html` and run it again to see it fail. The test compares numbers; it does not judge whether a sentence draws the right conclusion.

## capture-planner

> This folder is empty. Build a planner for multi-camera capture: one HTML file that runs offline. I place and aim cameras around a room, and see at once which parts are seen by how many cameras and how uncertain a triangulated point would be there. Let it suggest a better placement of the same cameras. Test the geometry against cases with a known answer. Look at your own screenshots before you call it done, and make it something we would be proud to show.

Check it with `node test.js` (23 tests). The room is seen from above: camera height and things that block the view are not included. To see the tests catch a fault, change `w=1/(d*d*s*s)` to `w=1/(d*s*s)` in a copy of `index.html`: four tests fail. One line was added afterwards, and is marked in `index.html`: the panel beside the room is filled when the page opens, where the agent's version left it empty until the pointer first moved.

## proposal

> This folder is empty. Invent a short call for proposals from a made-up research funder, with numbered requirements that a proposal must meet: the sections it must contain, word limits, a budget ceiling, and that every claim about earlier work carries a reference. Then write a two-page proposal that answers the call, on multi-camera light field capture for 3D telepresence. Add a check that fails if a requirement of the call is not met, if the budget table does not add up to the sum stated in the text, or if a reference is cited but not listed, and show that it can fail. One command must rebuild everything.

Check it with `python check.py --pdf proposal.pdf`, and see it catch three planted faults with `python check.py --selftest`. The agent was told not to cite real literature, since it could not open any paper: all six references are placeholders that a person must replace after reading the sources, and the check reports them as open. The check counts and matches text. It cannot judge the science, the budget, or whether a reference supports its sentence.

## What the agents reported about the way there

Taken from their closing reports, since only the results are left in the folders.

- **light-field.** The first test run hung for over three minutes because of slow lookups, and after a change the capture takes 0.6 s. Two tests counted points hidden from a camera as errors, and those were masked. Screenshots showed fat halos around the cards; dividing the cameras into four half-apertures lowered the RMS depth error of the middle view from 52.6 to 5.8 cm. The side panel was clipped and was resized. Known weakness: from the camera at (2, 3), 86 % of the pixels are within 5 % of the true depth, against 98.7 % from the middle.
- **report.** The second page ran into the footer. A sentence gave the end of the tested range to one baseline when it held for two. Table headers held numbers that were not tied to the data, and the test refused them.
- **capture-planner.** The viewing cones spilled outside the room, a hint covered the axis labels, and the error ellipse was too small to see. One test failed because its own limit was wrong, and it was replaced by the exact formula.
- **proposal.** The first pages were a fifth and a half empty, so the type was enlarged. A page break fell inside a heading and was moved. The overhead was restated as "about 17 percent" after the agent computed it from the budget.
