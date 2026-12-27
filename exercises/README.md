# Exercises: let an agent work until a check passes

Three starter kits. Each is a folder in which the parts that the talk describes are already in place, so that you can begin with the work itself:

| In the kit | What it is |
| --- | --- |
| The material: `inbox/`, `data/`, or your own papers in `sources/` | What the agent works on |
| `TASK.md` | What to make, what finished means, a first request to copy, and three levels |
| `AGENTS.md` | The rules the agent follows |
| `check.py` | The check that says when the work is finished |

A kit is a task with its guardrails. It is not a solution, and it is not a puzzle: nothing is hidden in the material, and each `TASK.md` says what its data holds. You give an agent (Codex, Claude Code or similar) a copy of one kit folder and let it work until the kit's `check.py` passes. Then you read the result critically, because the check cannot do that for you.

All data in the kits is synthetic. Nothing in them is real, personal or unpublished.

## How to do it

1. Pick one kit from the table below. If you are unsure, take 1-tool: it needs nothing from you.
2. Copy the kit folder out of this repository, to a place of your own. Do not work inside the repository, so that your copy of it stays as it came. If you do not have the repository yet, the green button **Code** on its page at GitHub gives a ZIP file to download, or the address to clone.
3. Open your agent in the copy, and look at the permission before the first request. An exercise needs the agent to write files in the copy, and Codex suggests reading only in a folder without Git, as a copied kit is. Let it ask each time: **Ask for approval** in the Codex app, **Manual** in the Claude app, or `claude --permission-mode default` in a terminal. Codex in a terminal has the command for working in the folder, `codex --sandbox workspace-write --ask-for-approval on-request`. If the agent answers that it may only read, change the permission and ask again. When you have seen how it behaves, **Auto** in either app lets it go on with fewer questions.
4. Ask the agent: "Is Python 3 installed here? If not, tell me how to install it." The check needs Python 3 and no packages.
5. Open `TASK.md` in the copy, and send the agent the request under "First request to copy". Choose a level that suits you: each `TASK.md` has "first time", "comfortable" and "experienced".
6. When the agent says it is done, run `python check.py` yourself, in a terminal opened in the copy (`python3` or `py` on some systems; [getting-started.md](../getting-started.md) says how to open one). Without a terminal, ask the agent: "Run python check.py and show me everything it prints", and look for a line that begins with FAIL. Do not take its word for it.
7. Read the result with a critical eye. Passing the check is the start of the review, not the end.

If you only chat with AI, you can do the same with copy and paste: give the chat the contents of `TASK.md` and `AGENTS.md` and the files it needs, and run the code it gives you. It is slower, but the check works the same way.

## The kits

| Kit | You make | Time to first result | Needs from you |
| --- | --- | --- | --- |
| [1-tool](1-tool/TASK.md) | A small tool that cleans 14 messy measurement files into one table and a log | About 30 to 45 minutes | Nothing; the data is included |
| [2-brief](2-brief/TASK.md) | A one to two page research brief where every claim traces to a paper | About 45 to 60 minutes | A question of your own and 3 to 8 papers you have read |
| [3-explore](3-explore/TASK.md) | An offline web page for exploring a benchmark, and three findings | About 30 to 60 minutes | Nothing; the data is included, and a browser to open the page |

"First result" means a version that passes the check at the first level. The higher levels take as long as you give them.

## Things to know

- The agent is told not to change the check or the data. If it does anyway, the check is meaningless; look at the folder when you finish.
- Agents run code and write files in the folder you give them. Give them the copy, not your own work.
- Do not put unpublished results, personal data or anything you may not share into a kit if your agent sends it to an online service.
