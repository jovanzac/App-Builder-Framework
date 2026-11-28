---
name: app-plan
description: Features, dependencies, build groups and milestones.
disable-model-invocation: true
---
# /app-plan

Split the brief into features that can be built side by side.

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** `project.json`, `docs/brief.md`, `docs/architecture.md`, `docs/deploy.md`, existing features and plan. No architecture (and not poc): say `/app-design` comes first, or ask whether to skip it with a logged reason. Screens people will see (`run` in `project.json`, or screens in the architecture) but no `docs/design/system.md` (and not poc): say `/app-look` comes first, or ask whether to skip it with a logged reason. A plan exists: ask whether to detail the next milestone or rework it.
- **Needed:** approval at the end.
- **Helpful:** what they want to see first, what can wait, how parallel to go.

Ask the helpful ones in one short round, with the default you will use otherwise, then work.

Constraints in the brief bind. If a good plan breaks one (more features than asked, a tool they refused), show both the plan within it and what it would cost to keep it, and let the user choose. Never exceed one silently.

`python framework/fw stage` names the planning model; if this session runs on a lighter one, say so once.

## Steps
1. **Features.** Default shape is a vertical slice (interface, logic, data, tests). Anything that can be shown working by itself is fine: an engine part, a pipeline stage, a model, a level.
2. **Size** S (under half a day), M (about a day), or L for work that gets worse when cut up.
3. **Care:** `critical` (failure would hurt), `novel` (nobody is sure how; an experiment comes first), `signature` (must be excellent). Use sparingly.
4. **Order.** M0 is a walking skeleton (it also sets `run` in `project.json` if there are pages): repo, gates, one thin path through every layer; personal and up also deployed if hosting is ready. With `docs/design/system.md`, M0 also holds a *design foundation* feature: `docs/design/tokens.css` in the stack's form, the base components with their states, one page showing them, `[judge]` against `docs/design/chosen/`. Features with screens depend on it, and each gets a `[judge]` criterion: matches `docs/design/system.md`, compared with the chosen mockup where there is one. Riskiest, newest and most-needed work early; the signature visible early.
   Very large products: give features a `track:` (mobile, platform, data), each with its own waves (`python framework/fw wave --track mobile`).
5. **Build groups.** Prerequisites first and small. Where features meet, one small feature fixes the contract, then both sides go at once. Different places per feature. Short chains. Groups form a graph, not a queue. If the app is naturally sequential, leave it so.
6. **Write** `docs/plan.md` (milestones and groups with exits, from `framework/templates/plan.md`) and, for the next one or two milestones, a file per feature from `framework/templates/feature.md` at `docs/modules/<module>/features/<ID>-<slug>.md`. Later milestones stay one line per entry, with `covers: SC-…` where they carry a success criterion. Add `docs/modules/<module>/MODULE.md` (personal and up), and module `decisions.md` (standard and up).
   - Walk the edges in `framework/guides/tests-errors.md` while writing criteria.
   - Criteria say what is true for whom, not how to code it. `[test]` unless it needs `[measure]` (with a number) or `[judge]` (look, feel, fun, writing).
   - `touches` names modules or files a lane would change; it decides what can run together. Too broad makes everything sequential.
   - Resolve small questions with a stated default; ask the user only the costly ones, in one batch.
7. `python framework/fw validate`, fix errors, and reconsider groups marked SLOW. Then `python framework/fw wave` after committing on base to see what would start.
   Standard and up, or any `critical`: the `architect` agent attacks the plan before you show it (missing features, criteria that cannot fail, wrong order, hidden coupling). Fix what is right.
8. **Show:** milestones and what each lets them try, group map, how many lanes can run at once, the critical path, what more lanes would gain, what is deferred. Get a yes or changes.
9. **After a yes:** `python framework/fw stage --advance --approved`, `git add -A`, commit `docs: plan`. Further milestones start at stage `plan` on their own.

Run commands from the project folder, plainly (`git add -A`, no `cd …  &&` or `git -C` in front: those need approval). Write files with Write and Edit, not through the shell. File names use letters, digits and dashes only.

Short by default: a feature file is typically under 3 KB, longer when the feature needs it.

## Ends with
Next: `/app-build`. `/clear` first is fine.
