# F0 results

Status: MEASURED, 2026-11-25. Defaults below approved by the user the same day. Claude Code 2.1.330, Windows, Sonnet 5.5 for every role.

Lab: a throwaway Python repo in session scratch space. Three small features (T-01 parse amounts, T-02 split a bill, T-03 category summary), graded by tests kept outside the repo.

## Assumptions

| Assumption | Result |
|---|---|
| Builder starts near 20k | **Better: about 8.4k** as a subagent, 7.5k as the main agent. Reviewer about 6.4k. Seven tools, no connectors, very short project files; a real project will be higher |
| Full session, for comparison | 34k with ECC off, about 48k with ECC on. Headless CLI, tiny project; a desktop session with connectors starts higher |
| Lean lanes build as well as full sessions | **No difference found, but not proven.** See below |
| `worktree.baseRef: "head"` | **Works.** All lanes started from the local commit, including one that origin did not have |
| Builder can call the reviewer | **Works** in 3 of 3 lanes, confirmed in the transcripts |
| `disable-model-invocation` hides a skill | **Works.** Asked what it could see, the model listed the normal probe skill only (one probe, self-reported) |
| Project setting switches ECC off | **Works.** 316 ECC skills listed become 0, all agents 80 become 9, and the session start drops by about 13k (the two probes also differed by one MCP server) |
| Agents survive long builds and usage limits | **Not tested.** Builds took about a minute. Needs a longer run in F3 or a pilot |

## Same features, both ways (round 2)

Full = one headless session per feature, ECC on, all tools. Lean = builder agents under one orchestrator, ECC off.

| | Lean | Full |
|---|---|---|
| Hidden tests | 3 of 3 features pass | 3 of 3 features pass |
| Own tests, one per criterion | All pass | All pass |
| Critical or high review findings | 0 | 0 |
| Cost, three features | $0.36 including the orchestrator | $0.79 |
| Input processed (mostly cache reads) | 0.59M | 2.00M |
| Wall time | 61 s, three at once | 63–80 s, three at once |
| Highest context in a builder | 16k | 59k |
| Code | Same algorithms | Same algorithms; a few more test cases and docstrings |

Full sessions with ECC **off** were run later, same features: all hidden tests pass, $0.44, 0.98M input, starting at 33 to 35k.

So against full sessions without ECC, lean lanes cost about 17% less and processed 40% fewer input tokens. Most of the difference to the column above (54% and 70%) comes from ECC being off, not from lean lanes.

**How far this goes**
- One valid run per side, small features. Everything passed, so the test has a ceiling: it would show a large quality loss, not a small one.
- T-02's lean report miscounted the existing tests (it said two, there is one). The code and tests were right. Reports are not evidence: gates must be rerun by script.
- The full T-03 session mentioned a stale summary of an earlier session in its context. It had no visible effect.

## Round 1, not comparable

All three lean lanes stopped with nothing committed ($0.26). Builders wrote files through shell redirection, which headless permissions refuse, and they obeyed the refusal. Full sessions met the same refusal and recovered with Write. Their code passed the hidden tests too ($0.77). Round 2 added one line to both sides: change files only with Write and Edit, one plain command per Bash call.

## Defaults (approved)

1. Runner: `agents`, provisionally. Confirm on an M or L feature in F3 before it is final; `--sessions` stays.
2. Framework creates lane worktrees with `isolation: worktree` and `baseRef: head`.
3. The builder calls the reviewer itself.
4. ECC off in project settings, `disable-model-invocation` on `/app-*`.
5. Every builder prompt carries the Write/Edit rule.

## For F1 and F3

- `fw doctor`: make one tiny real call (`auth status` said logged in while calls returned 401), and check folder trust (untrusted folders ignore `permissions.allow`).
- `fw wave`: a lane that ended with no commit is *stalled*, not done. The round 1 lanes exited with code 0.
- ECC's fact-forcing gate blocked 1–3 calls in every full session.
- Worktrees of finished lanes stay on disk: `fw merge` must remove them.
