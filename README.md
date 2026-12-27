# Agentic workflows in research: the workshop folder for visual AI

This repository holds what you need for a workshop on working with AI agents in research: three exercises to do with an agent, four examples of what one agent made from a single request, and a sheet for getting started. It belongs to the talk *Open the folder*, which explains the method. The examples and the data are about 3D imaging: light fields, camera placement and depth measurement.

All data here is synthetic. Nothing in the repository is real, personal or unpublished.

## Get your own copy

With [Git](https://git-scm.com/install/):

    git clone https://github.com/Realistic3D-MIUN/agentic-workshop-visual-ai.git

Without Git, press the green **Code** button on the repository's page at GitHub and choose **Download ZIP**.

## What is here

| Folder or file | What it is | Start with |
| --- | --- | --- |
| [getting-started.md](getting-started.md) | The five steps from the talk: install an agent, open a folder, set the permission, make the first requests, choose a task | The sheet itself |
| [exercises/](exercises/README.md) | Three kits. Each is a folder with material, a task, rules for the agent and a check that says when the work is finished | [exercises/README.md](exercises/README.md) |
| [examples/](examples/README.md) | Four folders that each began empty and were filled by one agent from one request, with the request, the time it took and the check it wrote | [examples/README.md](examples/README.md) |
| [shared/](shared/README.md) | What participants made and learned, added after the workshop | [shared/README.md](shared/README.md) |

## Try the examples in your browser

GitHub shows the source of a web page and does not run it. The examples run from the repository's web site:

- [Light field lab](https://realistic3d-miun.github.io/agentic-workshop-visual-ai/examples/light-field/): move the viewpoint, refocus after the capture, and compare the estimated depth with the true depth
- [Capture planner](https://realistic3d-miun.github.io/agentic-workshop-visual-ai/examples/capture-planner/): place cameras in a room and see how uncertain a triangulated point would be
- [Report](https://realistic3d-miun.github.io/agentic-workshop-visual-ai/examples/report/report.html): two pages in which every number is tied to the data by a test
- [Proposal](https://realistic3d-miun.github.io/agentic-workshop-visual-ai/examples/proposal/proposal.html): two pages checked against an invented call

They also open from your own copy, without a network.

## Check that the repository is whole

    python check_all.py

It runs the tests of the four examples, and confirms that the data of each kit is unchanged, that no kit holds results of an earlier run, and that each kit's check starts as it should. It needs Python 3 and [Node.js](https://nodejs.org/), and no packages. The same command runs at GitHub on every change.

## Share what you made

After the workshop, add your workflow, a tip and what you learned to [shared/](shared/README.md). The page there says how, step by step.

## For an AI agent

Read [AGENTS.md](AGENTS.md) before you change anything here.
