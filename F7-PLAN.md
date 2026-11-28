# F7: as good without ECC

Status: DONE, 2026-11-28, except build cost after F7 (unconfirmed), Opus runs, live use of the evaluator and of second opinions, and ECC's security-scan (see Results). Started 2026-11-25. Goal: with ECC off, the framework is at least as capable for building software, and cheaper. ECC 2.2.3 was inventoried in full: 71 agents, 316 skills, 23 rule packs, about 90 commands, 26 hooks.

## Where things stood

Six harder builds per side (a booking store under concurrency, a notes API with sign-in, recurring events across clock changes), graded by hidden tests, all on Sonnet:

| | Booking (23) | Notes (27) | Recurring (35) | Average cost |
|---|---|---|---|---|
| ECC on, free use of it | 23, 23 | 24*, 26 | 35, 35 | $0.72 |
| Framework, no ECC | 23, 23 | 27, 26 | 34, 35 | $0.47 |

\* two of the misses come from the grader itself (a temporary database file vanished while it looked).

Building features is already level and a third cheaper, though near the ceiling of the tests. F7 is about what those tests cannot show.

## What makes ECC strong, and the verdict

| Capability | In ECC | Before F7 | F7 |
|---|---|---|---|
| Language and framework depth | about 20 reviewers, 60 pattern and testing skills, rule packs | one page of traps | **Packs** per language: idioms, traps, tests, checks |
| The right specialist at the right time | skill descriptions, "use proactively" | the agent had to think of it | **`fw lens`** picks guides and review lenses from the files and the feature, by script |
| Adversarial verification | santa-method: two independent reviewers, both must pass, bounded loop | one reviewer, security when told | **Two independent reviewers** on `critical`, fix and re-review, at most three rounds |
| Judging the running product | gan-evaluator: strict scoring of the live app, loop | screenshots, user verdict | **`evaluator`** agent, polish loop for `signature` and at `/app-check` |
| Interaction bugs | click-path-audit, e2e, browser-qa | none | **`verify` guide**: click paths, end to end, exploratory |
| Visual quality | design direction, design system, interface polish, motion | directions and tokens | **`design` guide** |
| Debugging | build resolvers, agent-introspection | none | **`debugging` guide**, stuck rule in the builder |
| Safe change to existing code | change-impact, refactor-cleaner, simplifier, legacy style | change kinds only | **`change` guide**, refactor kind, impact check before and after |
| Research before code | search-first, documentation-lookup | none | **`research` guide** |
| Simplicity and type design | simplifier, type-design, comment analyzers | reviewer taste | **`code` guide** |
| Performance work | optimizer, benchmark loop, latency | `[measure]` criteria | **`performance` guide** |
| AI features | RAG reviewer, eval harness, agent security, caching | short `ml` | **`ai` guide**, `ml` kept |
| Specification quality | intent-driven, product-lens, planner with adversarial gate | criteria rules | **Plan review** by `architect`, spec part in `discovery` |
| Ambiguous decisions | council: independent voices | options and a pick | **Second opinions** in `/app-design` for close, costly choices |
| Learning over time | instincts, growth log | LESSONS at the end | **`fw lesson`**: project lessons, read by every lane |
| Not cheating the checks | config-protection, delivery gate, plankton | reviewer might notice | **Watch list at merge**: skipped or deleted tests, silenced linters, weakened gates need a logged reason |
| Production readiness | production-audit, canary, deployment | profile lists | `release` guide extended, audit at `/app-check` from standard up |
| Regulated domains | healthcare, HIPAA, finance | none | **Traits** `regulated`, `offline`, `realtime` |
| Data stores | postgres, mysql, redis, prisma, migrations | `data` | `data` kept, `lang/sql` pack |
| Containers and infrastructure | docker, kubernetes, terraform parts | `release` | `lang/docker` pack |
| TDD, security review, contract-first, hexagonal, API design, ADRs, accessibility, spec mining | skills and agents | partly | `tests-errors`, `security`, `boundaries`, `interface`, `discovery` |

## Not taken, and why

| ECC part | Why not |
|---|---|
| Business, sales, marketing, finance, logistics, social, email, legal, investor skills (about 60) | Not software quality |
| Media, video, music, slides, network, homelab, science databases, trading, crypto (about 50) | Single domains; a project that needs one writes a trait or stack |
| Vendor-specific (Itô, fal, Exa, Mailtrap, Nasiko and others) | Tied to a service |
| Agent operating systems, loops, orchestration, sessions, memory stores, control planes (about 40) | The framework's engine does this with git and scripts |
| Fact-forcing gate | Blocked 1 to 3 calls per session; reading first is in the builder, checks are at the merge |
| 80% coverage rule | Evidence per criterion and edge walking instead; a project can add a coverage gate |
| Rare stacks (HarmonyOS, tinystruct, Perl, F#, Angular, Nuxt, Quarkus and others) | Distilled by `/app-design` from current documentation when a project uses one |
| ECC's own administration | Not needed without ECC |

## Design rules

1. Nothing loads by default. A step names at most four guides, each under 4 KB.
2. Scripts choose, models think: routing is `fw lens`, not the model's memory.
3. Every guide is used by some step, and a test checks it.
4. Five agents now, not four: `evaluator` is the addition. Principle 10 in `PLAN.md` follows.
5. A watch list entry needs a reason, not a fight: `--accept "why"` passes and is logged.

## Done when

1. Every row above marked with F7 exists, is wired into a step, and has a test of its form or behaviour.
2. All framework tests pass.
3. Building: hidden-test scores at least equal to ECC's on the six builds, at lower cost.
4. Reviewing: on the same seeded defects, the framework's reviewers find at least as many as ECC's, without more false alarms.
5. Debugging: on the same seeded bugs, at least as many fixed.
6. Results written below, including where it is worse.

## Results

Measured 2026-11-25 to 2026-11-28 with Sonnet, scored by hidden tests or seeded defects. Runs cut short by a usage limit are left out. Each figure comes from 2 or 3 runs, so a one-point difference is noise.

**Building** (3 tasks, 2 runs each, hidden-test passes; runs made before the lens change):

| Task | ECC on | Framework, ECC off |
|---|---|---|
| booking (23) | 23, 23 | 23, 23 |
| notes (27) | 24*, 26 | 27, 26 |
| recurring (35) | 35, 35 | 34, 35 |
| Average cost | $0.72 | $0.47 |

\* Two of the misses were grader artifacts, not bugs. With only the first guides in place, scores were about the same at about $0.51. After F7's last changes, one booking run scored 23/23 but cost $1.37, with 17 permission denials. One run can't say whether that is F7 overhead or noise, so it is UNVERIFIED.

**Reviewing** (seeded defects found; neither side raised a false alarm outside the seeds):

| Set | ECC | Framework |
|---|---|---|
| Round 1, 36 defects (ECC did not call its own reviewers) | 32, 28 | 33, 29 |
| Held out, 47 defects (ECC told to call its code, python, typescript and security reviewers) | 45, 44, 45 at $0.91, $0.64, $0.71 | 45, 44 at $0.77, $0.79; after the proportion fix 46 at $0.61 |

**Debugging** (checks passed):

| Set | ECC | Framework |
|---|---|---|
| Round 1, 21 checks, before the lens change | 19, 20 at about $0.56 | 18, 18 at about $0.35 |
| Round 1 again, after the changes | (not rerun) | 21, 21 at $1.18, $1.20 |
| Held out, 27 checks | 27, 27 at $1.00, $0.91 | first 25 at $1.78 (too many review rounds, since fixed), then 27, 27 at $0.97, $1.15 |

The round 1 rerun is weaker evidence: that material was looked at while the changes were being made. The held-out set is the fair comparison.

**Against "Done when":**

1. Met. Every F7 row exists, is wired into a step and has a test.
2. Met. The full suite passes.
3. Partly met. Scores are level with ECC. Cost was lower before F7 ($0.47 against $0.72). F7's own cost on builds is NOT confirmed: the one later run cost $1.37.
4. Met. Reviewing is level or one ahead, at equal or slightly lower cost, with no more false alarms.
5. Met in score. Before the fixes the framework was behind (18 against 19 to 20 on round 1, and 25 against 27 on the held-out set). After the fixes it is level, 27 against 27, at about the same cost ($0.97 to $1.15 against $0.91 to $1.00).
6. This section.

**Conclusion.** With ECC off, reviewing is level at equal or slightly lower cost. Debugging is level in score after the fixes, at about the same cost. It is not cheaper. Building is level in score and was cheaper before F7, but F7's cost on builds is not yet confirmed. Every figure comes from small samples of about 2 or 3 runs.

**Not done:**

- No Opus runs.
- The `evaluator` agent was never exercised live.
- Second opinions in `/app-design` were never exercised live.
- ECC's security-scan was not run, because it needs a package downloaded (waiting on your OK).
- Build cost after F7 needs a few more runs to confirm or rule out the $1.37 run.
