---
name: app-ship
description: First deploy, later deploys, rollback.
disable-model-invocation: true
---
# /app-ship

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** `docs/deploy.md`, gates, the user's to-dos, `docs/deploy-log.md`, `deploy` in `project.json`.
- **Needed:** a go-ahead for this deploy. "You decide" is not one.
- **Helpful:** release notes, timing.

## Steps
   First deploy, standard and up: read `framework/guides/release.md`.
1. **Pre-flight:** base checked out and clean, `python framework/fw gate full` green, to-dos for this milestone done, secrets present (check names, never print values), backup where the tier needs it. Anything missing: list it and stop; offer what can be done meanwhile.
2. **First deploy:** set up what `docs/deploy.md` chose. Accounts, payment and secret values are the user's to enter. Put the commands in `project.json`: `"deploy": {"run": "…", "smoke": "…", "rollback": "…"}`. Standard and up: CI does the deploy; commit its workflow.
3. **Ask for the go-ahead**, showing what (commit and changes since last), where, cost, how it is undone. One go-ahead covers one deploy.
4. `python framework/fw deploy --approved`. It runs `deploy.run`, then `deploy.smoke` against the live target, and logs one line. If the smoke test fails it says so: show why and offer rollback.
5. **Rollback:** with the user's yes, `python framework/fw deploy --rollback --approved`, which smokes again. Data changes are not undone by a rollback: say what that means here.
6. Last milestone: the tier's launch list (`framework/profiles/<tier>.md`), and monitoring switched on and seen to work.
7. Offer to add what was learned to `framework/LESSONS.md` and the saved preferences.

## Ends with
What is live, where, smoke result, how to roll back. Next: `/app-plan` for the next milestone, or done.
