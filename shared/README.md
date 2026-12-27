# Shared: what we made and learned

After the workshop, each participant adds one folder here, so that the rest of the group can read it, run it and build on it. The repository is public, so read the last section before you add anything.

## What to add

One folder with a short name of your choice, for example `shared/depth-table-cleaner/`. Start from a copy of the folder [_template](_template/README.md). In its `README.md` you answer four questions:

1. **The workflow.** What did you ask the agent to do, and in which steps?
2. **A tip.** One thing you would tell a colleague before they start.
3. **An example of the output.** A file, a picture or a link.
4. **What you learned.** Also what did not work.

Add the rule file you used (`AGENTS.md` or similar) and the check, if you wrote any. They are what a colleague can reuse.

## Before the first time

Git signs every change with a name and an e-mail address, and in a public repository both can be read by anyone. If Git has never been used on your computer, tell it who you are:

    git config --global user.name "Your Name"
    git config --global user.email "you@example.org"

If you do not want your address to be public, use the no-reply address that GitHub gives you under **Settings**, **Emails**.

Then find out where you may write. If you have been given write access to this repository, work in your copy of it. If not, which is the case for most people outside the group, press **Fork** on the repository's page at GitHub. That gives you a copy of the repository under your own account. Point your copy on the computer at it, with your GitHub user name in place of YOUR-NAME:

    git remote set-url origin https://github.com/YOUR-NAME/agentic-workshop-visual-ai.git

## How to add it, with Git

1. Make a branch of your own: `git switch -c share-your-short-name`
2. Copy `shared/_template` to `shared/your-short-name` and fill it in.
3. Save it in Git: `git add shared/your-short-name`, then `git commit -m "Share your-short-name"`
4. Send it to GitHub: `git push -u origin share-your-short-name`
5. Open the link that the last command prints, and press **Create pull request**. From a fork, GitHub proposes this repository as the place to send it to, which is right.
6. Somebody else in the group reads it and merges it.

If the push in step 4 is refused, you do not have write access: make the fork described above, and repeat step 4.

An agent can do these steps for you. Ask it to read this page first.

## What must not be added

- No unpublished results, and no data from partners or from people.
- No passwords or keys. Look through the files the agent wrote before you commit them.
- No papers or other material that you may not spread. Link to them instead.
- Nothing that tells what is hidden in the data of the exercises. Others will do them after you.
