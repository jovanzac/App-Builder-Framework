---
name: app-check
description: Full gates and a live run of the app, so you can try the milestone.
disable-model-invocation: true
---
# /app-check

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** milestone, exits, how to run the app, open `[judge]` items.
- **Needed:** the user's verdict on `[judge]` items, after it is shown.
- **Helpful:** device or browser to try.

## Steps
1. `python framework/fw validate` and `python framework/fw gate full`, in the background; report in under 10 lines. A missing gate is missing, not passed. E2E missing where the tier wants it: say so.
2. Check each build group's exit in this milestone.
3. **Run the app** and walk the milestone's exit and the brief's success criteria it covers, as a user would: real browser, device or shell. Screenshots for anything visible: `python framework/fw shot @path docs/evidence/<milestone>/<name>.png` (`@` alone is the start page, `--cookie name=value` for a signed-in one) (`--size 1280x800` for desktop) starts the app from `run` in `project.json`, takes the picture and stops it; look at each one with Read. Note what surprised you, not only what failed.
   Something to see, play or use, from personal up: `evaluator` on the milestone. Below its pass mark: its fixes become changes before you show it, or are shown with it. Otherwise walk it as in `framework/guides/verify.md`.
   Standard and up: audit against `framework/guides/release.md`; say what would break first in real use.
4. **Show** it: how to start it, what to try first, the `[judge]` items with what to look at. A screen with a chosen look (`docs/design/chosen/`): put its screenshot beside the mockup it should match, and name the differences you see. Collect verdicts. A no reopens the feature (`status: planned`, what was wrong under `## Notes`).
5. Production: `security-reviewer` and `architect` on the milestone diff.
6. Do not fix here. Problems go through `/app-change`.
7. All good and the user says so: `python framework/fw stage <M> --advance --approved`, commit `docs: check <M>`.

## Ends with
Gates, exits, verdicts, open problems. Next: `/app-build` if the next milestone is already planned, else `/app-ship`, `/app-change` or `/app-plan`.
