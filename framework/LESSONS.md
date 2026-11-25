# Lessons

What earlier projects taught, newest first. The family tree lessons (L1 to L16) are in section 1 of `PLAN.md` in the framework's own repo. `/app-ship` offers to add to this file.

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

## Measured

- Pilots: a poc page in one session; a chore rota web app (9 of 9 features, all gates pass); a duplicate-file tool (11 of 11, 100k files scanned warm in 25.7 s, 190 moves undone byte for byte in a check the builders never saw). One measurement was finished by hand. `/app-check` could not take screenshots or finish its walk unattended.
- Rerun after the fix, "at most 5 features" gave exactly 5.
- Lanes start at 8 to 10k tokens; reviewers at 6k; full sessions at 34k, or 48k with ECC.
- Three small features: lean lanes cost 54% less than full sessions (ECC on) and passed the same hidden tests. One run, small features: it would show a large quality loss, not a small one. A medium `critical` feature passed hidden tests twice, with no full-session run to compare.
- Builders peaked between 13 and 76k, under the 120k target.
- A usage limit stopped both pilots mid-build. Nothing was lost; the next session resumed.
- `fw cost` agreed exactly with Claude Code's own totals for one session.

## Not known yet

- Strong models, `--sessions`, pull-request mode, hosted deployment, stores, macOS and Linux.
- Whether a person finds the questions and plans right.
