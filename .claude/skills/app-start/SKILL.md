---
name: app-start
description: Start a project. Scale, idea, preferences and constraints become a brief.
disable-model-invocation: true
---
# /app-start

Turn an idea into a brief the user approves. Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** `project.json` (if it exists, the project is started: say where it stands and which command is next, then stop), files already here besides the framework, `~/.claude/app-framework/preferences.md`.
- **Needed:** scale; the idea; starting point (new, rebuild of a prototype, existing repo).
- **Helpful:** what would make it great, examples liked, constraints, deadline, budget.

Use AskUserQuestion where the answer is a choice, recommended option first; plain questions for anything open. If it is unavailable, ask in text and stop. "You decide" is a valid answer. Never ask what you can find out (but do not guess scale or idea from a folder name), or what would change nothing.

## Steps
0. **Set up first.** `CLAUDE.md` is still the framework's own and `git remote` shows no `framework` remote: this clone was never set up, and its `origin` is still the framework's repository. Run the steps of `.claude/skills/app-setup/SKILL.md` first, then go on here.
1. **Open** with two or three lines on what will happen. Ask in one round whatever is missing of:
   - scale: **poc** prove it · **personal** you, family, friends · **standard** real users, small business · **production** public or commercial
   - starting point, and deadline or budget if any
   - the idea in their own words, and: *what would make this great, not just done?*
2. **Read the profile** `framework/profiles/<tier>.md`, only that one, and the first line of each file in `framework/traits/`. If the stakes do not fit the scale (real money or personal data at poc), say so once and recommend; the user decides.
   The idea part of `framework/guides/discovery.md` helps when the idea is vague.
3. **Follow up**, a few questions per round. Each says what its answer would change. In order: who uses it and the one thing it must do well; what is out of scope; data (what, how sensitive, how much); platforms, offline, integrations; numbers; what they would check to call it done. Typical total: poc 5, personal 10, standard 16, production 24. These are not caps: ask more when a wrong guess is costly, fewer when the idea is clear, and stop at "enough". Settle the rest as stated assumptions.
4. **Preferences**: if the file exists, show it and ask once "use these?". Otherwise ask, in the same round as other questions, about languages and frameworks liked or refused, tests, look, hosting accounts. Offer to save them to that file; write it only after a yes.
5. **Stretch**: offer one or two stronger versions of the idea, to take or leave. Name the signature: the few things that must be excellent.
   One part needs more, or less, care than the rest (a sync engine, a throwaway screen): propose a dial, such as `modules.sync.tests: production`, written to `dials` in `project.json` (`python framework/fw scope` after).
6. **Playback**: brief, tier, traits, signature, and assumptions with defaults. Ask for changes or approval. Say that approval also sets up the repo (next step). Claude settings were settled by `/app-setup`; ask only if that did not happen (no `.claude/settings.json`): they guard pushes and secrets and hold app code until the plan is approved. ECC is not a question: `fw init` always switches it off here, since the framework does not use it.
7. **After a yes:**
   - `python framework/fw init --name <name> --tier <tier> --traits a,b --signature "…"` (repeat `--signature`). Add `--fresh` when the folder holds only the framework (it keeps that history on branch `framework`), `--settings` if the user agreed. A trait with no file: write `framework/traits/<name>.md` first, in the same form, with them.
   - Write `docs/brief.md` from `framework/templates/brief.md`: poc half a page, production up to three. Success criteria are `- SC-1 …`, each checkable. Drop headings that say nothing. Every limit or wish the user stated goes under *Constraints the user set* in their words: later commands run in fresh sessions and see only the files.
   - `python framework/fw stage --advance --approved`, then `git add -A` and commit `docs: brief`, so `project.json`, `CLAUDE.md` and the rules are in it too.
8. **Rebuild or existing repo**: before step 3, read the old code (read only, as in `framework/guides/discovery.md`) into `docs/discovery.md`: inventory, behaviour to keep, gaps. Offer to make the old path read-only with a deny rule in `.claude/settings.json`. For an existing repo the framework's files must live in it: list what would be copied and get a yes first.

**poc continues straight on.** Put the stack (from preferences), one line on how it runs or is hosted, a checklist of the core path and, if people will see it, three looks in one line each (one recommended, as in `framework/guides/design.md`) into the playback, so one yes covers all of it. The chosen look goes into the brief. No mockups; `/app-look` can come later. Then advance the stage to `build` with `--advance --approved`, build the checklist, write the smoke test, run the app, and show the result. No other documents.

Run commands from the project folder, plainly (`git add -A`, no `cd …  &&` or `git -C` in front: those need approval). Write files with Write and Edit, not through the shell; folders are made for you.

## Ends with
The next command (`/app-design`; for poc, what to try) and that `/clear` first is fine, since everything is in files. Nothing is pushed.
