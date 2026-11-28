# Lessons

What earlier projects taught, newest first. `/app-ship` offers to add to this file.

## Building the framework, 2026-11 (F0 to F6)

Labs and pilots were headless Claude Code runs on Windows, every role on Sonnet, with answers scripted by the builder of the framework. Nobody but a script has used it yet.

| What happened | What changed |
|---|---|
| A lane ended normally having committed nothing | No commits and quiet means stalled. Reports are never evidence; `fw merge` reruns everything |
| A lane report miscounted tests; a deploy report called a committed log uncommitted | Same |
| Builders wrote files through shell redirection and were refused | Builders use Write and Edit, one plain command per call |
| A just-started lane looked stalled, so another session could have taken it over | Quiet time comes from when the branch last moved |
| An orchestrator would not resume lanes named `resume` because the skill said "stalled" | One word for one thing |
| A saved, half-finished lane was merged without a builder looking at it | A resumed lane always goes back to a builder |
| `/app-design` went ahead with no brief because it was told to decide | It stops; a design without a brief is a guess |
| A limit said in `/app-start` ("at most 5 features") never reached `/app-plan`, which made 9 | The brief has *Constraints the user set*. Nothing said in chat survives unless it is in a file |
| A lane was held waiting for a `[judge]` verdict | Lanes never wait for one; a missing note is a note, not a refusal |
| A docstring conflict was treated as the user's decision and held six features | Only a conflict about what the app does is |
| An untracked leftover folder stopped every build | Untracked files are a note |
| A finished lane lacking evidence could not go back to a builder | `fw resume --back` |
| A folder held open by a process stopped `fw resume` on Windows | The branch is freed, the folder stays |
| A long benchmark was killed again and again when the headless session stopped waiting | Long measurements run in the foreground, or smaller |
| `auth status` said logged in while calls failed; untrusted folders ignore `permissions.allow` | `fw doctor --live`; doctor notes trust |
| `.claude/rules/` is refused in unattended runs | Stack rules fall back to `docs/` and a link in `CLAUDE.md` |
| A broken test file was committed because a pipe hid the exit code | Check exit codes with `pipefail` |

## Found while closing the gaps

| What happened | What changed |
|---|---|
| A saving was credited to lean lanes that mostly came from switching ECC off | Change one thing at a time when comparing |
| Builders and `/app-check` could not start the app on a spare port, so nobody looked at the page | `run` in `project.json`; `fw shot @path file.png` starts, pictures and stops it |
| Settings existed that nothing read | A test checks every template setting is used |
| Asking for a wave twice counted it twice | Same features, same wave |

## F7

| What happened | What changed |
|---|---|
| Agents ran the script that named the guides, and opened none | The script prints the pages |
| Fixing the reported bugs left the same mistakes next door | The sweep in `debugging` |

## Measured

- Pilots: a poc page in one session; a chore rota web app (9 of 9 features, all gates pass); a duplicate-file tool (11 of 11, 100k files scanned warm in 25.7 s, 190 moves undone byte for byte in a check the builders never saw). One measurement was finished by hand. `/app-check` could not take screenshots or finish its walk unattended.
- Rerun after the fix, "at most 5 features" gave exactly 5.
- Lanes start at 8 to 10k tokens; reviewers at 6k; full sessions at 34k, or 48k with ECC.
- Three small features: lean lanes cost $0.36, full sessions $0.44 with ECC off and $0.79 with ECC on; all passed the same hidden tests. Turning ECC off saved more than lean lanes did. One run, small features: it would show a large quality loss, not a small one. A medium `critical` feature passed hidden tests twice, with no full-session run to compare.
- Builders peaked between 13 and 76k, under the 120k target.
- A usage limit stopped both pilots mid-build. Nothing was lost; the next session resumed.
- `fw cost` agreed exactly with Claude Code's own totals for one session.

## Not known yet

- Strong models, `--sessions`, pull-request mode, hosted deployment, stores, macOS and Linux.
- Whether a person finds the questions and plans right.

## What the design answers

| # | Problem | Answer |
|---|---|---|
| 1 | Scale is decided last, so plans are trimmed after they are written | Scale is the first question |
| 2 | Long plans are written up front and go stale | Short feature files; detail is worked out against real code |
| 3 | Too many questions | Ask only what changes the outcome. The rest is a stated assumption you can veto |
| 4 | Sessions carry a large context before any work starts | Lanes run as agents with only the tools the work needs |
| 5 | Tool output dominates context | Gates run through a wrapper: full log to disk, a few lines to the model |
| 6 | Generic rule packs fill context | One distilled rule file per stack |
| 7 | The model does mechanical merging | A script syncs, settles known conflicts, gates, merges and cleans up |
| 8 | Decisions are relayed and renumbered between logs | `merge=union` and no sequence numbers, so lanes append directly |
| 9 | Slow gates run the same tests twice | Three levels with a time budget |
| 10 | Backend and frontend are planned apart and rejoined | One vertical slice, one file |
| 11 | Parallel lanes edit the same hotspots | Features declare what they `touch`; per-module registration |
| 12 | Hooks that parse shell text block legitimate work | Native git hooks and permission rules, one small Claude hook |
| 13 | Lanes stall unnoticed | Resuming stalled lanes is the first step of every build |
| 14 | Nobody runs the app until everything is built | Every milestone ends with a live run |
| 15 | Hosting set-up is discovered at the end | The deploy plan lists your to-dos with the milestone that needs each |
| 16 | Parts of a kit go unused | Only the path actually used is kept |
| 17 | The look was one line of the design step and never reached the builders | `/app-look`: mockups side by side before the plan; the choice binds builders, reviews and the milestone check |
