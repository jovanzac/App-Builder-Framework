# Handbook: how it works and why

For people. What to run when is in `GUIDE.md`.

## The idea

Quality first, then room to build something great, then tokens. Scripts do what is mechanical, models do what needs judgement, and everything that matters is in files and git, so any step can start in a fresh session.

Three kinds of rules: **protections** (no secrets in git; nothing pushed, deployed or bought without your yes; no force push; nothing unverified called done) never bend. **Quality floors** (evidence, reviews, milestone runs) can be raised freely; lowering one takes your OK and one line in the decision log. Everything else is a **default** you can step past.

## Scale

A tier (`framework/profiles/`) sets how much process and hardening you get, never how good the app may be. Traits (`framework/traits/`) add care only where the app needs it. `fw scope` compiles both, with the signature and dials, into `.claude/rules/scope.md`, the only one of these files a session loads. Dials in `project.json` raise one row for one module.

## Files

| File | Holds | Written by |
|---|---|---|
| `project.json` | tier, traits, stage per milestone, modules, gates, hotspots, models, deploy commands | commands, you |
| `docs/brief.md` | the idea, limits you set, checkable success criteria (`SC-1`) | `/app-start` |
| `docs/architecture.md`, `docs/deploy.md` | approach, hosting, your to-dos | `/app-design` |
| `docs/design/` | the look: `system.md`, `tokens.css`, the chosen mockups, the ones not chosen, `compare.html` | `/app-look` |
| `docs/plan.md` | milestones and build groups, each with an exit | `/app-plan` |
| `docs/modules/<module>/features/` | one file per feature: the truth about it | `/app-plan`, builders |
| `decisions.md` | why, append only | builders, commands |
| `.fw/` | logs, gate results, merge history; not in git | `fw` |

## project.json, the parts you may edit

- `lanes`: `start` (how many), `staleMinutes` (quiet this long means stalled), `runner` (`agents` or `sessions`), `merge` (`local`, or `pr`: `fw merge --approved` pushes the branch and opens a pull request with `gh`), `tools` (`docs` and `browser` come with the builder; any other name makes lanes run with the full tool set).
- `dials`: one row of the tier table for the whole app (`"review": "standard"`) or one module (`"modules.sync.tests": "production"`). `tests` decides whether criteria need evidence, `review` whether lanes call the reviewer; the other rows guide through the scope rule.
- `models`: `routine`, `care` (care marks, size L, M0, lanes that failed a gate twice or drew a serious review finding), `plan` (shown by `fw stage` before planning), `escalate`.
- `modules`: globs per module, so gates know what was touched. A file in no module counts as touching all. `moduleDeps`: `{"web": ["auth"]}` means web is re-tested when auth changes.
- `gates`: commands for `quick`, `affected`, `full`. `{modules}` is replaced by the touched ones. They run in the system shell.
- `hotspots`: `{"glob", "do": "regenerate" or "relock", "run"}` for files every lane changes.
- `run`: `cmd`, `env`, `ready`: how `fw shot @path file.png` starts the app; `{port}` and `{data}` are filled in.
- `deploy`: `run`, `smoke`, `rollback`.
- `progressUrl`: where the progress snapshot is published (`fw progress --url`).

The full gate also scans tracked files for secrets. Defaults stepped past are remembered; `fw doctor` names one that is often in the way.

## A feature's life

Up to three small features of one module that would wait for each other share a lane.

`planned` → a builder branches `feat/<ID>-…` in its own worktree → `done` on that branch → `fw merge` → `done` on base. Ready means every dependency is done on base. Two lanes never share a `touches` entry by default.

Evidence: a `[test]` criterion needs a test whose name carries feature and number (`test_auth_02_ac_3_…`, or `AUTH-02 AC-3` in a title); `[measure]` and `[judge]` need a line under `## Evidence`. `fw merge` and `fw validate` look for it. It proves that something exists with that name, not that it is good: that is the reviewer's and your job.

## Merging

`fw merge`, per finished lane: merge base into the lane, settle hotspots, run `quick` and `affected`, merge into base with `--no-ff`, remove worktree and branch. It reruns everything itself because a lane's report is not evidence. Anything it cannot settle it leaves exactly as it was and names.

Exit codes: 0 fine · 1 failed · 2 not possible as asked · 3 some lanes not merged, or gate missing · 4 base is red · 5 smoke test failed.

## Agents

`builder` (own worktree, calls the others), `reviewer` (two independent ones on `critical`), `security-reviewer`, `architect` (designs and plans), `evaluator` (judges the running app, scores it, loops on `signature`). Lanes start at about 10k tokens; a full session measured 34 to 48k. `fw cost` reports tokens beside quality, from local transcripts.

## Guides

`framework/guides/` holds one-page guidance, and `guides/lang/` a page per language. `fw lens <ID>` prints the ones that fit a feature, from its words and files; `fw lens` on a branch does it from the diff, with the review lenses; `--files` and `--kind` serve other work. It prints the pages because agents did not open pages they were only told about. Nothing loads by default. ECC is not used: `fw setup` and `fw init` always switch its plugin off in the project (`enabledPlugins` in `.claude/settings.json`), since it only added tokens. `F7-PLAN.md` in the framework's own repo says what came from it.

**The look** is chosen from mockups by `/app-look`, before the plan: two or three directions as real pages, side by side in `docs/design/compare.html` (`fw look`), the user picks or mixes. The choice becomes `docs/design/system.md` and `tokens.css`, a rule that loads for interface files, a design-foundation feature in M0, and a `[judge]` criterion on every screen. `fw lens` prints `system.md` with the design and interface pages, and the evaluator judges screens against it. Running `/app-look` again changes the look and plans the restyle.

`docs/lessons.md` is the project's memory: one line per mistake worth not repeating (`fw lesson`), read by every lane.

At merge, a **watch list** stops a lane that skipped or removed tests or dropped gate steps, until someone gives a reason (`--accept`, logged). Silenced checks, changed check settings and leftovers are shown.

## Hooks

Git: secrets, rewritten decision logs, non-UTF-8 docs, commit format, only docs and chores straight to base. Turn on with `fw doctor --fix`. Claude: one hook holds app code until the plan is approved (`fw stage --unlock` lifts it); it sees edits, not files written through a shell. It works once `framework/templates/settings.json` is installed as `.claude/settings.json`. These prevent accidents. They are not a security boundary.

## Remotes

A clone's `origin` is the framework's repository. `fw setup` (run by `/app-setup`, and by `fw init --fresh` if setup was skipped) renames it to `framework` and sets its push address to `no-push-framework-is-fetch-only`, so `fw upgrade` can still fetch from it but no push can reach it. `--remote <address>` makes the new app's repository `origin`; it refuses the framework's own address. In a repo that is not a fresh framework copy, `origin` is left alone.

## Changing the framework in your project

Add traits, stacks and skills freely; `fw upgrade` takes newer framework files, shows first, keeps what you changed, deletes nothing. `fw guide` refreshes the guide after adding a skill.
