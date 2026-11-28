---
name: app-setup
description: Once, right after cloning. Cuts the copy loose from the framework's repository, sets the app's own, turns on the safeguards.
disable-model-invocation: true
---
# /app-setup

A fresh clone still points at the framework's repository. This makes it the new app's copy. Anything typed after the command is an answer already given (an address is the new remote).

## Inputs
- **Finds by itself:** `git remote -v`, `python framework/fw doctor`, whether `.claude/settings.json` exists, whether the ECC plugin is on, whether `project.json` exists.
- **Needed:** the new app's repository address, or "none for now".
- **Helpful:** whether to install the Claude settings and switch ECC off here.

## Steps
1. **Look.** Run `git remote -v` and `python framework/fw doctor`. A `framework` remote already fenced (push address `no-push-framework-is-fetch-only`) and an `origin` that is not the framework: setup is done; say so, and offer only what is still missing (a remote, settings). `project.json` exists and `CLAUDE.md` is not the framework's own: this is a started project, so change only what the user asks.
2. **Ask in one round** (AskUserQuestion where it is a choice, recommended first):
   - the new app's repository address (an empty repo they created), or none for now. Say plainly: either way the framework's address stays only as a fetch-only remote called `framework` for `fw upgrade`, and nothing can be pushed to it.
   - install the Claude settings? (recommended: they guard pushes and secrets, and hold app code until the plan is approved)
   - if the ECC plugin is on: switch it off in this project? The framework does not need it, and that saves tokens, but it also removes ECC's own safety hooks here. Its own question, not bundled.
3. **Do it:** `python framework/fw setup` with `--remote <address>` if one was given, `--settings`, `--ecc-off` as agreed. It renames the clone's `origin` to `framework` and blocks pushes to it, makes the given address `origin` (or leaves none), turns on the git hooks, and installs settings. If it refuses the address as the framework's own, ask again.
4. **Check:** `git remote -v` again and `python framework/fw doctor`, and show both in a few lines. Fix what is the user's machine to fix (git or Python too old: say what to install). Not yet trusted by Claude Code: tell them to open this folder once in Claude Code interactively and accept, or lanes will be refused commands later.
5. Nothing is committed or pushed here. The first push to the new `origin` happens only when the user asks, later.

Run commands from the project folder, plainly (no `cd …  &&` or `git -C` in front: those need approval).

## Ends with
Where `origin` points (or that there is none), that the framework is fetch-only, what is on, what the user still has to do. Next: `/app-start`. `/clear` first is fine.
