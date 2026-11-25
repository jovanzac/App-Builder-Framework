# F7: as good without ECC

Status: IN PROGRESS, 2026-11-25. Goal: with ECC off, the framework is at least as capable for building software, and cheaper. ECC 2.2.3 was inventoried in full: 71 agents, 316 skills, 23 rule packs, about 90 commands, 26 hooks.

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

(to be filled in)
