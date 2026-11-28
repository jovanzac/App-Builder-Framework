---
name: app-build
description: Build ready features in parallel lanes. Takes groups, features, --lanes N, --auto, --sessions.
disable-model-invocation: true
---
# /app-build

Scripts choose, builders build, scripts merge. Stay thin: do not read feature code here.

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** stage, ready features, stalled lanes, collisions (`fw doctor`, `fw wave`).
- **Needed:** answers the next features depend on (open items under `## Questions` in their files).
- **Helpful:** groups or features by name, number of lanes, attended or `--auto`, where to follow along (`--sessions`).

Ask once, only if something is missing; often nothing is.

## Steps
1. `python framework/fw doctor`. Fix what is yours to fix; report the rest. Dirty tree or red base: stop. Stage is not `build`: name the command that comes first.
2. `python framework/fw wave --json` plus any groups, features or `--lanes` given. Say in two or three lines what will start.
3. **Resume first.** Every entry under `stalled` has been quiet too long or has stopped: resume it without asking. `python framework/fw resume <ID>` saves its unfinished work as a commit and frees the branch. Then always start a builder on that branch, even if it looks finished: a stopped builder may have skipped its tests or review. Entries under `running` that this session did not start are active elsewhere or died moments ago: leave them; `fw wave` moves dead ones to `stalled` after `lanes.staleMinutes`.
4. **Start lanes**: one message, one `builder` agent per lane, in the background, with the model `fw wave` named. Tell each: feature file, branch, base, new or resumed, the `guides` from the JSON, and whether to call the reviewer itself (`review` in the JSON), and any small features that ride along (`with`: same branch and worktree, one after the other).
   - `novel` features: point to the experiment's note in `docs/explore/`; if there is none, say so and suggest `/app-explore` before building.
   - `signature`: ask the builder for two variants where that helps, and for the `evaluator` loop.
   - Use the agent the JSON names. `general-purpose` means the project lists tools the builder lacks (`extraTools`): start it with worktree isolation and the text of `.claude/agents/builder.md`.
   - `runner` is `sessions`, or `--sessions` was given: start each lane as its own session with the same brief, if this app has a tool for that. If not, print one command per lane for the user to run, `claude -w <ID> "<brief>"`, and say that merging waits for `/app-finish`.
   - poc with one or two features: build here, no agents.
5. **As each lane reports**, do not take its word: run the steps in `.claude/skills/app-finish/SKILL.md` for it (`fw merge <ID>`), conflicts included. Attended: merge when the wave is in. `--auto`: merge each at once and start the next ready feature in the free place.
   Findings that come back in a second lane: `python framework/fw lesson "…"`, so every later lane knows.
6. **A lane that failed** holds only its dependents. Same gate failed twice: `fw wave` moves it up a model. A costly question: put it under `## Questions`, carry on with the rest, ask at the end.

A lane you started that still runs is not a reason to stop: wait for its report, however long (background lanes report by themselves).

**`--auto` stops** when no lane runs and nothing more can start, base is red, a milestone's last feature is merged (its turn to be tried), or this context is long: stop at a clean point and name `/app-build --auto` for a fresh session. Production never merges without the user's yes.

## Ends with
Per lane one line: merged, waiting or held, and why. Proposals and open questions. Next command, and `/clear` first if this session is long.
