# Getting started

The five steps from the talk, ready to follow. The harnesses change often: if a step here does not match what you see, the harness's own page (linked under each heading) is right and this sheet is old.

1. Install
2. Open a folder
3. Set the permission
4. Make the first requests
5. Choose a task

Steps 1 to 3 depend on the harness. Both of the harnesses below come as a desktop app with buttons and as a version for the terminal, a window where you type commands. The agent is the same in both, so choose what you are comfortable with.

## Steps 1 to 3 with Codex, from OpenAI

Every ChatGPT plan lists Codex, the free one as it is rolled out. [Documentation](https://learn.chatgpt.com/docs/quickstart)

In the desktop app:

1. Install the **ChatGPT desktop app**, from the Microsoft Store on Windows or as a download for macOS.
2. Sign in with your ChatGPT account, open a folder, and select **Codex** in the product selector.
3. Set the permission. To begin carefully, select **Ask for approval** beneath the message box. In a folder without Git it starts in read-only by itself. Later, the preset **Auto** lets it work in the folder and ask before it goes outside.

In a terminal:

| Step | Command |
| --- | --- |
| 1 Install, Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 \| iex"` |
| 1 Install, macOS and Linux | `curl -fsSL https://chatgpt.com/codex/install.sh \| sh` |
| 2 Open a folder | `cd my-folder`, then `codex` |
| 3 Begin carefully, reading only | `codex --sandbox read-only --ask-for-approval on-request` |
| 3 Later, work in the folder | `codex --sandbox workspace-write --ask-for-approval on-request` |

While it runs: `/plan` to plan first, `/model` for model and effort, `/permissions` for what it may do, `/init` for a first AGENTS.md, `/diff` to see what has changed.

## Steps 1 to 3 with Claude Code, from Anthropic

Needs a paid Claude plan. [Documentation](https://code.claude.com/docs/en/quickstart), and for the [desktop app](https://code.claude.com/docs/en/desktop-quickstart)

In the desktop app:

1. Install the **Claude desktop app** for Windows or macOS.
2. Sign in, click the **Code** tab, choose **Local**, then **Open folder…**
3. Set the permission. To begin carefully, set the mode selector under the message box to **Manual**. It then asks before each edit and each command. Check the mode before your first message. Later, **Auto** lets it go on without asking, and risky steps are blocked. The **Changes** card shows what it changed.

In a terminal:

| Step | Command |
| --- | --- |
| 1 Install, Windows (PowerShell) | `irm https://claude.ai/install.ps1 \| iex` |
| 1 Install, macOS and Linux | `curl -fsSL https://claude.ai/install.sh \| bash` |
| 2 Open a folder | `cd my-folder`, then `claude` |
| 3 Begin carefully, it asks each time | `claude --permission-mode default` |
| 3 Later, work without asking each time | `claude --permission-mode auto` |

While it runs: `/plan` before a request to plan first, `/model` and `/effort`, `/init` for a first rule file, `/rewind` to undo its edits. `/rewind` does not undo what commands have changed, so use Git as well.

## Before the first real folder

- What the agent opens is sent to the company that runs the model. Leave out personal data, passwords, and the grant applications and manuscripts that you review for others. Ask first about unpublished results and material from partners.
- On a private account, look up the setting for training on your data and decide: [Claude](https://claude.ai/settings/data-privacy-controls), or *Data controls* in ChatGPT.
- Work on a copy, or in a folder with [Git](https://git-scm.com/install/), so that everything can be undone.

## Step 4, a recipe for the first requests

You need a harness open in a folder, a copy of some real work in that folder with nothing secret in it, the permission set to ask each time, and half an hour. Then type these, one at a time:

1. Let it look: "Look through this folder. Tell me what is here, what is missing and what you would ask me."
2. Let it interview you: "Interview me until you can write down what finished means. Save the list in this folder."
3. Take one small step: "Make a plan. Do the first step, show me and stop."
4. Set the bar, then leave it. First change the permission to work in the folder, then: "Write a check for each line in the list. Show me that each one can fail. Then work until all of them pass."

## Step 5, choose a task

Take one of the three kits in the folder [exercises](exercises/README.md), or a task of your own.
