---
name: app-explore
description: Experiment freely, at any point. Spikes, prototypes, competing variants (--variants N).
disable-model-invocation: true
---
# /app-explore

The sandbox. Works before any plan, even before a brief. Only the protections apply: no secrets in git, nothing pushed, deployed or bought without a yes, no force push, nothing unverified presented as done.

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** related code, earlier notes in `docs/explore/`.
- **Needed:** what the user is curious about.
- **Helpful:** number of variants, what would convince them, a limit if they want one.

## Steps
1. One experiment: `git checkout -b explore/<name>` here when the tree is clean (or in a worktree under `.fw/explore/` while lanes run). No commit in the repo yet: make a first one with the user's OK.
2. Build. No gates, reviews, criteria, documents or size limits. Any tool, language, model. Commit on the branch so nothing is lost.
   - `--variants N`: one general agent per variant, in parallel, each with worktree isolation and a deliberately different idea ("calm", "dense", "playful"; or three algorithms), written so they cannot converge. Each starts with `git checkout -b explore/<name>-a` (`-b`, `-c`), writes files with Write, runs its result, commits, and reports branch, output and what did not work.
3. **Show** them side by side (`git show explore/<name>-a:<file>` reads without switching): run them, screenshots or numbers against what would convince the user. Say honestly which did not work.
4. **End** with `docs/explore/<name>.md` on base (what was tried, what we learned, numbers) and one of:
   - **adopt**: as a decision, as a feature (`/app-change` or `/app-plan`), or the code itself through a normal lane, where it gets tests and review. Name the branch in the feature's Notes.
   - **continue**: leave it.
   - **park**: `git tag parked/<name> explore/<name>`, then remove its worktree (`git worktree remove`) and branch (`git branch -D`, safe once tagged).
   - **drop**: remove worktree and branch, after the user said so.

## Ends with
What was learned, the choice, and the next command.
