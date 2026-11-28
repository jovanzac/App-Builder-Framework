---
name: app-design
description: Choose stack, architecture and modules, then the deployment plan.
disable-model-invocation: true
---
# /app-design

Two checkpoints: the approach, then deployment. Each needs the user's yes.

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** `project.json`, `docs/brief.md`, `.claude/rules/scope.md`, saved preferences, what is already designed. No `project.json` or no `docs/brief.md`: say `/app-start` comes first and stop, even if told to decide; a design without a brief is a guess. Already designed: ask which part to revisit (approach or deployment) and do only that.
- **Needed:** their choice of approach; hosting budget and who must reach it (skip either if the brief says).
- **Helpful:** accounts and domain owned, design references, stacks to avoid.

Ask in one round before working, only what is missing. "You decide" is fine.

Constraints in the brief bind: a choice that breaks one is shown as such and needs the user's yes.

`python framework/fw stage` names the planning model. If this session runs on a lighter one, say so once, so the user can switch before the thinking starts.

## A. Approach
1. Two or three stack options, judged by fit for the idea and its signature first, then familiarity, cost, speed. One recommended, one **ambitious**: what we would pick aiming for the best result. Any stack is allowed; `framework/stacks/` holds recipes for some, read only the ones in play. How well agents know a stack is a risk to mention, not a veto. Close or unproven: suggest `/app-explore`. A close choice that is costly to reverse: ask three fresh agents, each with only the question and the facts, as skeptic (attack the premise), pragmatist (shipping and running it) and critic (how it fails); show where they disagree, and the strongest case against your pick. Current facts as in `framework/guides/research.md`.
   Read from `framework/guides/` what the design needs: `boundaries`, `data`, `security`, `interface`, `ml`.
2. Architecture, one page where that is enough: context, modules with one line each and what they own, dependency direction, data sketch, cross-cutting rules. Boundaries follow data ownership. Architecture serves the app first, parallel work second.
3. Layout for parallel lanes: registration per module, strings per module, timestamped migrations, no shared index file.
4. Something people see: name the platform (web, phone, desktop, terminal, game) and the main screens in the architecture. The look is chosen next, from mockups, by `/app-look`; here only what the stack implies for it (component library, native controls, fonts it can ship). Something felt rather than seen (a model's results, a sound, an engine's feel): two or three directions with a real sample each, in `docs/design/`.
5. Production: run an architecture review with fresh eyes (an agent that has not seen this conversation), worst first; the user accepts or rejects each. Standard: offer it.
6. **Checkpoint A**: show the choice, modules and trade-offs. Get a yes.

## B. Deployment
1. Ask only what is missing: monthly budget, who must reach it, region or data rules, how much operations work, accounts and domain.
2. Read the matching file in `framework/deploy/`, and `framework/guides/release.md` from standard up; research anything unusual (GPU, edge, stores, devices, on-premises).
3. Two or three plans with cost, effort and limits, one recommended. Look prices and free-tier terms up now, with the date and source; if you cannot, say the price is unchecked. Never quote from memory.
4. **Checkpoint B**: get a yes. No account is created and nothing is bought here.

## Writes, after the yes
- `docs/architecture.md`, `docs/deploy.md` (choice, cost, constraints features must respect, the user's to-dos with the milestone that needs each).
- `.claude/rules/stack-<name>.md`: distilled rules for this stack and this user (start from `framework/guides/lang/<language>.md`, or `framework/guides/languages.md` and current documentation when there is none), about 80 lines at most, with `paths:` front matter so it loads only for matching files. Link the full source instead of copying it. If writing there is refused, use `docs/stack-<name>.md`, link it from `CLAUDE.md`, and say so.
- `project.json`: `modules` (globs), `moduleDeps`, `gates`, `hotspots`, and for anything with pages `run`: `{"cmd": "…{port}…", "env": {"X_PORT": "{port}", "X_DB": "{data}/app.db"}, "ready": "/healthz"}` (`{port}` is a free port, `{data}` an empty folder). Gates are commands that will exist after the skeleton; say so. Commands run in the system shell, so keep them portable.
- Unknown stack: write `framework/stacks/<name>.md` in the same form.
- ADRs in `docs/adr/` (standard and up) for choices that are hard to reverse. Personal: entries in `docs/decisions.md`.
- `python framework/fw stage --advance --approved`, `git add -A`, commit `docs: design`.

Run commands from the project folder, plainly (`git add -A`, no `cd …  &&` or `git -C` in front: those need approval). Write files with Write and Edit, not through the shell.

## Ends with
Next: `/app-look` when people will see screens, otherwise `/app-plan`. `/clear` first is fine.
