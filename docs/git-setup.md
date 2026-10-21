# GitHub connection

The local repository uses branch `main` and remote:

```text
https://github.com/JuliaMazine/graph-exc-bench.git
```

Remote inspection from the agent environment reached GitHub but failed because interactive HTTPS authentication was unavailable. The remote's contents have not been verified, and nothing was pushed.

In your own terminal, authenticate with your usual GitHub credential manager, SSH setup, or GitHub CLI. If you have the GitHub CLI installed:

```bash
gh auth login
gh auth setup-git
```

Then inspect the remote and push:

```bash
cd /home/j.mazine/repos/graph-exc-bench
git remote -v
git fetch origin
git branch -r
```

If the GitHub repository is empty, publish the local branch:

```bash
git push -u origin main
```

If `origin/main` already exists (for example GitHub created a README), preserve its history:

```bash
git merge origin/main --allow-unrelated-histories
# If conflicts occur, edit the named files, then stage and commit the resolution.
git push -u origin main
```

If the hosted default branch is `master`, substitute `origin/master` in the merge command and decide on the hosted default branch after pushing `main`. Do not force-push. Check source redistribution permissions before making the repository public. Never put a personal access token directly into a remote URL or tracked file.
