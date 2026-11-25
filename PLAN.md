# App framework: plan

Status: PROPOSED, 2026-11-24, revised 2026-11-25 (quality first, limits made flexible, room to experiment, build groups, skill guide, questions up front). F0 measured (F0-RESULTS.md), F1 to F6 built, pilots run (framework/LESSONS.md). Open: your judgement of the pilots, then the v1 tag.

A repo you clone to start any project. Skills take you from idea, to design and deployment plan, to a parallel build, to shipping. The depth of everything adapts to the scale you pick.

**Order of priorities:** quality, then room to build something great, then tokens. Tokens are saved by removing waste, never by removing thinking, checking or ambition.

**Contents**
1. [What the family tree project taught us](#1-what-the-family-tree-project-taught-us)
2. [Principles](#2-principles)
3. [Scale tiers and traits](#3-scale-tiers-and-traits)
4. [How you use it](#4-how-you-use-it)
5. [Stages in detail](#5-stages-in-detail)
6. [The build engine](#6-the-build-engine)
7. [Token design](#7-token-design)
8. [How ECC is used](#8-how-ecc-is-used)
9. [Progress tracking](#9-progress-tracking)
10. [Guardrails](#10-guardrails)
11. [Repo layout](#11-repo-layout)
12. [Building the framework](#12-building-the-framework)
13. [Decisions for you](#13-decisions-for-you)

---

## 1. What the family tree project taught us

Sources: the skills, hooks, project rules, templates and main planning docs, sample modules, git history, and the token records of your local family tree sessions (7,630 model calls). App code was not read.

### 1.1 What worked and is kept

| Practice | Why it worked |
|---|---|
| All state lives in git (status in the plan header, lane branches, worktrees) | Any command can run in a fresh session. Survived usage limits, lost connections and `/clear` |
| `/build-wave` → `/feature-build` → `/wave-finish` | 97 launch features in about 8 calendar days (14–23 Nov), with 18 committed question batches |
| Waves computed from dependencies, longest chain first, not from group order | Groups marked progress and exits without holding features back. Here they are kept and planned for parallel work from the start (5.4, 6.2) |
| Worktree per lane, lanes never merge | Parallel work without stepping on each other |
| Module docs: `MODULE.md`, append-only `decisions.md`, one plan per feature | A lane reads a few small files instead of the codebase |
| Acceptance criteria are the tests (`test_ac_3_…`) | "Done" is checkable by grep |
| Open questions settled in one batch per wave, defaults first | Lanes never stop to ask |
| Cheaper model for lanes, stronger model only for risky features | Large share of work on Sonnet |
| `wave.py` and `progress.py` as scripts | Planning a wave and refreshing the page cost almost no tokens |
| ADRs for hard-to-reverse choices, `decisions.md` for the rest | Clear, traceable reasoning |
| One task runner with one `check` entry point | Same gates locally and in lanes |
| Deployment-readiness list cited by every feature | Deployment rules applied while building, not after |
| Adversarial architecture review before planning | A second opinion before 120 plans were based on it |

### 1.2 What cost time or tokens, and the fix

| # | Observed | Fix in this framework |
|---|---|---|
| L1 | **Scale was decided last.** 120 detailed plans were written for a team-sized service (6 Nov), then trimmed by ADR-0025 (14 Nov) with a "Lean scope" section overriding each plan | Scale is the first question. Plans are only ever written at the right depth |
| L2 | **Plans written up front and long.** The 128 feature plans now total 1.4 MB (about 11 KB each); 27,000 lines of Markdown came before the first build wave, and parts went stale | Short feature file: goal and acceptance criteria, longer only where the feature needs it. Technical detail is worked out by the builder against real code |
| L3 | **468 open questions**, 295 addressed to you | Ask only what changes the outcome, with a typical count per tier. Everything else is a stated assumption you can veto |
| L4 | **Lane sessions started at 81–95k tokens** before any work. Average context per lane call was about 175k, so **roughly half of everything re-read was the fixed floor** | Lanes run as agents that carry only the tools the work needs. Reviewer agents in the same project started at **17–24k** |
| L5 | **Tool output dominated the rest.** Shell results were about 3.2M tokens against 0.5M for the file-read tool | Gates run through a wrapper: full log to disk, a few lines to the model |
| L6 | **Rule packs.** A full-stack lane could pull in about 65 KB (roughly 16k tokens) of mostly generic React, web, TypeScript and Python rules | One distilled rule file per stack, about 80 lines |
| L7 | **The orchestrator did mechanical work.** Main-checkout sessions (planning plus merging) were about 30% of re-read tokens | Sync, known conflicts, gates, merge, clean-up become a script. The model only handles real conflicts |
| L8 | **Decisions had a relay**: lane writes bullets, wave-finish re-logs each one, a checker verifies it | `merge=union` on `decisions.md` and no sequence numbers, so lanes append directly |
| L9 | **Slow gates.** Full check took 15–25 min (integration tests ran twice). One integration run took 95 min | Three gate levels with a time budget. Each test runs once |
| L10 | **Backend and frontend plans were split**, then rejoined in one lane | One vertical-slice feature, one file |
| L11 | **Shared hotspots.** Three lanes each raised the same i18n size cap. Migrations and registries clashed | Each feature declares what it `touches`; overlapping lanes are not scheduled together. Skeleton uses per-module registration |
| L12 | **Guard hooks parsed shell text** (about 15 KB plus tests) and, like ECC's fact-forcing gates, sometimes blocked legitimate work | Native git hooks plus permission deny rules. One small Claude hook |
| L13 | **Lanes stalled** on usage limits and lost connections, some ended while reviewers were still running, and lanes were invisible on your remote device | `fw doctor` before the first wave. Resuming stalled lanes is the first step of every build |
| L14 | **You asked to run the app locally and try the features only after all of them were built** | Every milestone ends with a live run you can click through |
| L15 | **Provider, domain and email were still yours to set up at the end** | The deploy plan lists your to-dos with the milestone that needs them |
| L16 | Parts of the kit were hardly used. Claude invoked `ecc:prp-plan` once across the monorepo sessions (typed commands not counted) | Only the path actually used is kept |

> Token figures come from your local transcripts. They measure re-read (cache-read) volume, which is the bulk of token traffic but is cheaper per token than fresh input.

---

## 2. Principles

1. **Quality wins.** If saving tokens and doing it well conflict, do it well. A saving stays only if measured quality is not worse (7.2).
2. **Guide, don't cage.** Very few rules are fixed. Everything else is a default you or the builder can step past with a reason (2.1).
3. **Scale first.** It sets the default depth of everything else, and can be raised for any part of the app.
4. **The model decides, scripts do.** Anything deterministic is code, costing no tokens.
5. **State lives in files and git.** Every step can start in a fresh session.
6. **Read what matters.** Each step starts from a short list of files and reads further whenever the work calls for it.
7. **Ask first, then work.** A skill collects what it needs at the start, in one round, and asks only what changes the outcome (4.3). `/app-start`, whose job is asking, may take a few rounds.
8. **Plan in rolling detail.** Enough to order and parallelise the next stretch of work. Later parts stay open to what you learn.
9. **Prove it.** A criterion without evidence, or a milestone that was not run, is not done.
10. **The framework stays small.** Its own parts: 10 user commands, 4 agents, 1 Claude hook, 1 CLI. This limits the framework only, never your app.

### 2.1 Three kinds of rules

| Kind | Examples | Can it be changed? |
|---|---|---|
| **Protections** | No secrets in git; nothing pushed, deployed or bought without your yes; no force push; no presenting unverified work as done | No. Short list, and none of them touches what you can build |
| **Quality floors** | Evidence per criterion, reviews, milestone runs, trait guards | Raise freely. Lowering one takes your OK and one line in the decision log |
| **Defaults** | Lane counts, question counts, file and feature sizes, models, stacks, architecture style, hosting shapes, token targets | Freely. Going past one prints a note at most. **It never stops work, trims scope or cuts a feature** |

Every number in this plan is a default unless it is listed as a protection or a floor.

---

## 3. Scale tiers and traits

### 3.1 Why tiers alone are not enough

Family tree was "personal" in scale but needed strict permissions and care with personal data. A single scale forces a choice between overkill and unsafe. So:

- A **tier** sets the default depth.
- **Traits** raise depth only where the app needs it.
- **Dials** let you raise any row below, for the whole app or one module. A personal app can have production-grade tests on its sync engine, or a poc can have a finished-looking interface.

A tier sets how much *hardening and process* you get. It never sets how good, ambitious or inventive the app may be.

### 3.2 Tiers

| | **poc** | **personal** | **standard** | **production** |
|---|---|---|---|---|
| For | Prove the idea | You, family, friends | Real users, small team or business | Public or commercial, failures matter |
| Optimises for | Speed to a convincing result | Cheap and maintainable | Reliability within reason | Correctness and operability |
| Typical questions (not a cap) | 5 | 10 | 16 | 24 |
| Planning docs | 1 page + checklist | Brief, 1–2 page architecture, feature files | + module docs, ADRs, glossary if needed | + threat model, SLOs, runbooks |
| Modules | Folders only | As few as fit (often 3–6), light `MODULE.md` | Enforced boundaries | Enforced boundaries + contracts |
| Decisions | None | One project log | Per-module logs + ADRs | Per-module logs + ADRs |
| Build | One session; parallel when parts are independent | Waves, starting at 3 lanes | Waves, starting at 4 lanes | Waves, starting at 4 lanes, you approve merges |
| Tests | Smoke test of the core path | One per criterion | + integration + E2E smoke | + contract, load, accessibility, security |
| Review | Self-check against the brief, live run | One per build group, on the merged diff | One per lane | One per lane + security + architecture per milestone |
| CI | None | Local gates | Hosted CI | Hosted CI with required checks |
| Environments | Local or free host | One | One + previews | Staging + production |
| Data safety | None | Backup if data matters | Backup + restore test | Backup, restore drills, migration safety |
| Monitoring | None | Uptime + error tracker (free) | + structured logs, alerts | + metrics, SLOs, on-call runbook |

Each tier is one short file with three lists: **Always**, **Not unless the idea needs it**, **Defaults for open questions**. This is `lean.md` from family tree, chosen up front instead of retrofitted. The middle list stops accidental extras (say, a message queue in a notes app). If the brief calls for one of those things, it goes in.

Lane counts grow with the project: `fw wave` suggests more lanes while merges stay clean and fewer when they clash.

### 3.3 Traits

`/app-start` detects these from your idea and confirms them. Each is a short file. **The list is open:** if your app needs one that is missing (real-time, offline, game loop, hardware, regulated data, heavy compute), `/app-start` writes it with you and it can be kept for later projects.

| Trait | Adds, at any tier above poc |
|---|---|
| `accounts` | One authorization policy, deny by default, route-access test |
| `sensitive-data` | Data inventory, export and erasure path, log scrubbing, encrypted backups |
| `payments` | Provider-hosted checkout unless an ADR justifies otherwise, idempotency, webhook verification, reconciliation |
| `public` | Rate limits, abuse controls, security headers |
| `ai` | Cost cap, prompt and output evaluation set, fallbacks |
| `i18n` | Per-module string files, key parity check |

At **poc**, a trait adds a warning and one guard (for example "test data only"), nothing else. With real money or real personal data, the skill recommends moving up, and those two guards stay on whatever the tier.

Family tree in these terms: `personal` + `accounts` + `sensitive-data` + `i18n`.

### 3.4 Changing scale later

`/app-change scale <tier>` compares the two profiles and turns the gap into ordinary features. Poc to anything else also asks per area: keep, harden or rewrite.

---

## 4. How you use it

```text
clone ─► /app-start ─► /app-design ─► /app-plan ─► /app-build ⇄ /app-finish ─► /app-ship
          scale, idea   stack, modules  features,     parallel    merge, gates,  deploy,
          preferences   DEPLOY PLAN     BUILD GROUPS  lanes       progress       verify
             ▲ you OK       ▲ you OK        ▲ you OK                   ▲ you try each milestone

          /app-explore: try anything, at any point, outside the pipeline
```

The arrows are the usual path, not a one-way street. You can return to any stage, and design or plan one part while another is being built.

### 4.1 First run

```powershell
git clone <framework-url> my-app
```

Open Claude Code in `my-app` and run `/app-start`. It renames the remote to `framework` (so you can pull framework updates later), and starts your project's own history on branch `main`. Nothing is pushed.

### 4.2 Commands

Type only the command. Anything after it is an optional shortcut, never required (4.3). Typing `/app-` lists them all. The prefix avoids clashes with built-in and ECC commands.

| Command | Purpose |
|---|---|
| `/app-start` | Scale, idea, preferences, constraints → brief |
| `/app-design` | Stack, architecture, modules, deployment plan |
| `/app-plan` | Features, dependencies, build groups, milestones |
| `/app-build` | Build in parallel: the next best features, named groups (`BG-2 BG-3`), or one feature. `--auto` keeps going |
| `/app-finish` | Merge finished lanes, run gates, refresh progress |
| `/app-check` | Full gates and a live run of the app |
| `/app-ship` | First deploy, later deploys, rollback |
| `/app-change` | New idea, changed rule, bug, or scale change after planning |
| `/app-explore` | Experiment freely: spikes, prototypes, competing variants |
| `/app-status` | Where things are and what to run next. Also answers "how do I…" from the guide |

You never need to remember the order: `/app-status`, and the last line of every command, name the next one and say whether to `/clear` first.

### 4.3 Every skill asks before it works

You never need to know a skill's inputs in advance. Each skill opens the same way:

1. **Look first.** It reads the project state and anything you typed, pasted or attached. It never asks for what it can find out.
2. **Say what it will do**, in two or three lines.
3. **Ask for the rest in one round**, recommended answer first:
   - *Needed:* cannot start without it.
   - *Helpful:* would improve the result. Each shows the default used if you skip it.
4. **Work.** If nothing is missing it goes straight here.

Answers can be picked from options or given in your own words, as files, links, screenshots or sketches. "You decide" is always a valid answer, except for a go-ahead to deploy or spend.

**Questions during the work are fine** when something new comes up or a wrong guess would be costly. Other work carries on while it waits. In unattended runs (`--auto`, lanes) small questions use the stated default and are listed in the report; costly ones stop only the part they affect.

| Skill | Finds by itself | Needed | Helpful |
|---|---|---|---|
| `/app-start` | Saved preferences, files already in the folder | Scale, the idea | What would make it great, examples you like, constraints, deadline, budget |
| `/app-design` | Brief, preferences, traits | Budget and reach for hosting, your choice of approach | Accounts and domain you own, design references, stacks to avoid |
| `/app-plan` | Brief, architecture, deploy plan | Your approval at the end | What you want to see first, what can wait, how parallel you want to go |
| `/app-build` | Ready features, stalled lanes, conflicts | Answers the next features depend on | Which groups, number of lanes, attended or unattended, where to follow along |
| `/app-finish` | Finished lanes, conflicts, gates | Nothing, unless a conflict is a real choice (merge approval in production) | |
| `/app-check` | Milestone, exits, how to run the app | Your verdict on `[judge]` items, after it shows you | Device or browser to try |
| `/app-ship` | Deploy plan, gates, your to-dos | Go-ahead for this deploy | Release notes, timing |
| `/app-change` | Affected features and decisions | What you want changed | Urgency, example of the wrong behaviour |
| `/app-explore` | Related code and earlier experiments | What you are curious about | Number of variants, what would convince you |
| `/app-status` | Everything | Nothing | |

Every `SKILL.md` carries this as an `Inputs` section in the same form, so all skills behave alike.

### 4.4 The guide: which skill, when, in what order

`GUIDE.md` sits at the top of the repo, is the first link in `README.md`, and is linked from the progress page. It is written for a person, quick to read, and contains:

1. **The map:** the order of the skills on one screen, with your checkpoints marked.
2. **Scenarios:** "I want to… → run this" (below).
3. **One short entry per skill:** what it does, when to use it, when *not* to, what it asks you, what it writes, what comes next, one example.
4. **Walkthroughs:** a poc in one sitting, a personal app over a few days, a production app.
5. **When something goes wrong:** stalled lane, failed gate, merge conflict, usage limit, changed mind.

Skill entries are generated from the `SKILL.md` files (`fw guide`), so the guide stays in step with them. Scenarios and walkthroughs are hand-written. A framework test fails if a skill is missing or a scenario names a command that does not exist. Skills you add to your own project are picked up as well.

| I want to… | Run |
|---|---|
| Start a new app | `/app-start` → `/app-design` → `/app-plan` → `/app-build` |
| Show something quickly | `/app-start`, scale poc |
| Try an idea before committing to it | `/app-explore` |
| Rebuild a prototype or continue an existing repo | `/app-start`, choose that starting point |
| Choose or change hosting | `/app-design` (deployment part only) |
| Build as fast as possible | `/app-build --auto`, or name several groups |
| Build one part first | `/app-build BG-3`, or one feature ID |
| Merge finished work | `/app-finish` |
| Try what has been built | `/app-check` |
| Fix a bug, add a feature, change a rule | `/app-change` |
| Pick between several looks or approaches | `/app-explore` with variants, then `/app-change` or `/app-design` |
| Go live, update, undo a release | `/app-ship` |
| Make it bigger (poc → personal → …) | `/app-change scale` |
| Continue after a break, limit or lost connection | `/app-status`, then what it names |
| Know where things are | `/app-status` or the progress page |

### 4.5 What each scale feels like

| | poc | personal | standard / production |
|---|---|---|---|
| Steps | `/app-start` runs everything to a working demo in one session | Three short planning steps, then waves | Same steps, deeper, with reviews |
| Your time | One question round, one OK | An OK per planning checkpoint, usually one question batch per wave | Same, plus milestone sign-offs |
| Commands you type | 1–2 | About 5 + one or two per wave | Same, plus merge approvals in production |

---

## 5. Stages in detail

The current stage is stored in `project.json`, per milestone, so a large project can design M3 while building M2. A stage advances when `fw stage` finds its outputs present and approved by you. You can skip ahead with one line of reason, which is logged.

### 5.1 `/app-start`: intake

1. **Scale and starting point** (one round): scale; new project, rebuild of a prototype, or existing repo; deadline or budget if any.
2. **The idea**, in your own words. Then one open question: **what would make this great, not just done?** The answer names the app's *signature*: the few things that must be excellent (a feel, a speed, a visual, an algorithm). The skill may also suggest stronger versions of the idea for you to take or leave.
3. **Follow-ups**, a few per round, recommended answer first. Each question must state what it would change; if nothing changes, it is not asked. The tier's number is typical, not a limit: if a wrong guess would be costly the question is asked, and you can say "go deeper" or "enough" at any time. Coverage, in priority order:
   - who uses it and the one thing it must do well
   - what is explicitly out of scope
   - data: what is stored, how sensitive, how much
   - platforms, offline, integrations
   - scale numbers (users, data, peak)
   - success criteria: what you would check to call it done
4. **Preferences**: coding style, languages and frameworks you like or refuse, test appetite, UI direction, commit and review habits, hosting accounts you already have.
   - Stored, with your OK, in `~/.claude/app-framework/preferences.md`. The next project shows them and asks once: "use these?"
5. **Playback**: brief, traits, assumptions with defaults. You edit or approve.

**Writes:** `docs/brief.md` (poc: half a page, production: up to 3 pages), `project.json`, `.claude/rules/scope.md` (tier, traits, dials and signature compiled into one short file). Profiles that were not chosen are never read again.

**Rebuild or existing repo:** one extra read-only step writes `docs/discovery.md` (inventory, behaviours to keep, gaps). The old path is made read-only by a deny rule.

**poc:** continues straight on: picks the stack from your preferences, states how it will be hosted in one line, writes a checklist, gets your OK, builds, shows you the running result.

### 5.2 `/app-design`: approach, tech, deployment

Two checkpoints, so deployment is settled after the idea and before any build.

**Checkpoint A: approach**
- Two or three stack options, led by fit for the idea and its signature, then your familiarity, cost and speed to build. One recommended. One is always the **ambitious** option: what we would choose if aiming for the best result. How well agents know a stack is mentioned as a risk, never used to rule one out.
- Any stack, language, engine, architecture or platform is allowed. If two options are close or unproven, `/app-explore` tries them instead of arguing.
- Architecture, one page where that is enough: context diagram, modules with one-line responsibility, dependency direction, data model sketch, cross-cutting rules.
- Boundaries follow data ownership, so parallel lanes rarely meet. The architecture is chosen for the app first and for parallel work second.
- Code layout chosen for **parallel safety**: per-module route registration, per-module strings, timestamped migrations, no shared "index" files that everyone edits.
- UI apps: two or three distinct design directions, each with a real sample screen to react to before building twenty. Then tokens for the chosen one. Same idea for games (feel prototype), ML (baseline result) and sound or motion work.
- Production: an adversarial review by the architect agent, worst findings first, you accept or reject each. Standard: optional.

**Checkpoint B: deployment**
- Asks only: monthly budget, who must reach it, region or data rules, how much operations work you accept, existing accounts and domain.
- Proposes two or three plans with cost, effort and limits, one recommended. Prices are checked live, never quoted from memory.

Starting points, not a menu. Anything else (GPU workloads, edge, multi-region, on-premises, consoles, devices) is researched for your case.

| Shape | poc | personal | standard | production |
|---|---|---|---|---|
| Static or client-only | Local or free static host | Free static host | Static host + CDN, previews | Static host + CDN, staging |
| Web app + database | Local, or one free app host | One small server with compose, or free app tier + managed database | Managed app platform + managed Postgres + CI | Containers on a managed platform, managed database with failover, infrastructure as code |
| Private use only | Local | Home server or private network | Same, behind SSO | Private cloud network |
| Mobile | Dev build | Internal testing track or sideload | Store release + staged rollout | Store release, staged rollout, crash budget |
| Desktop, CLI, library | Run from source | Release binary or private package | Signed releases via CI | Signed, versioned, rollback channel |
| Jobs, bots, data, ML | Local script | Scheduled job on one host | Managed scheduler + alerts | Queue, retries, monitoring |

**Writes:** `docs/architecture.md`, `docs/deploy.md` (choice, cost, the constraints features must respect, **your to-do list with the milestone that needs each item**), `.claude/rules/stack-*.md`, ADRs (standard and up), gate commands in `project.json`.

### 5.3 `/app-plan`: features, build groups and milestones

1. Split the brief into features. The default shape is a **vertical slice** (API, UI, data and tests together). Where that does not fit, any piece that can be shown working by itself is fine: an engine subsystem, a pipeline stage, a model, a level, a protocol.
2. Sizes S (under half a day), M (about a day) or **L**. Prefer S and M, since they run in parallel and review well. L is for work that would get worse by being cut up (a solver, a renderer, a sync engine): it gets its own lane, internal checkpoints and a written approach.
3. Mark what needs extra care: `critical` (failure would hurt), `novel` (nobody is sure how yet), `signature` (must be excellent). See the table below.
4. Write one feature file each (goal, criteria, dependencies, touches), in full for the next milestone or two. Later milestones stay as one-line entries until they come closer, so learning can reshape them.
5. Arrange features into **build groups** made for parallel work (5.4), and groups into **milestones**. Each milestone ends in something you can run. Groups and milestones have exit criteria, kept in one short file, `docs/plan.md`.
   - **M0 is a walking skeleton**: repo, gates, one thin path through every layer (for a game, one playable loop; for ML, a baseline end to end). For personal and up it is also deployed if hosting is ready.
   - Riskiest, newest and most-depended-on features come first, and the signature is visible early, so you can react while it is cheap to change.
6. `fw validate` checks: every success criterion in the brief maps to a feature or a later milestone, no unknown or circular dependency, no duplicate IDs. Size is only a warning.
7. Shows you: milestones, the build group map, how many lanes can run at once, critical path, an estimate of the gain from more lanes, what is deferred. You approve.

**Care marks**

| Mark | What it adds |
|---|---|
| `critical` | Strongest model, written approach, security review or a second reviewer |
| `novel` | An experiment first (`/app-explore`), strongest model, plan updated from what was learned |
| `signature` | Strongest model, two or more variants where it helps, review by *experience* (does it feel right) as well as by code, your sign-off. Polish rounds continue until you are happy |

**Evidence per criterion.** Not everything worth building can be asserted in a unit test, so each criterion says how it is proven: `[test]` (default), `[measure]` (benchmark, accuracy, load, with a number), or `[judge]` (look, feel, writing, fun: shown to you with screenshots, recording or a playable build). Lanes do not wait for a `[judge]` verdict: you give it at the milestone, and a no reopens the feature.

**Feature file** (typically under 3 KB, longer when needed; the single source of truth for that feature):

```markdown
---
id: AUTH-02
title: Sign in and sessions
module: auth
status: planned        # planned | in-progress | done | dropped
group: BG-2            # each group belongs to a milestone
size: M                # S | M | L
care: [critical]       # any of critical, novel, signature
deps: [AUTH-01]
touches: [auth, app-shell]
---
## Goal
Two sentences: what changes for whom, and what is not included.

## Acceptance criteria
- AC-1 [test] Given …, when …, then …
- AC-2 [measure] Sign-in completes in under 300 ms at p95
- AC-3 [judge] The first screen feels calm and obvious

## Notes
Rules, interfaces or edge cases the builder could not guess. Links, not copies.

## Questions
- Resolved (default): …
```

There is no catalogue, roadmap table or coverage report to maintain. `fw` generates those views from the files.

### 5.4 Build groups

A **build group** is a set of features planned so they can be built at the same time. It is the main way to go faster.

| Term | What it is | Who uses it |
|---|---|---|
| **Milestone** (M1) | A result you can try. One or more build groups | You |
| **Build group** (BG-2) | Features that can be built side by side, with one exit | You and the planner |
| **Lane** | One builder in its own worktree, with one or a few features | The build |
| **Wave** | Whatever lanes are running now, from one or several groups | The build |

How `/app-plan` makes groups fast:

- **Prerequisites first.** What several features need goes into an earlier group, kept as small as possible.
- **Agree the contract, then split.** Where features meet, one small feature first fixes the shared interface (API schema, events, types, component props). Both sides then build against it at once instead of waiting for each other.
- **Different places.** Features in a group touch different modules or files. If two collide, one moves or the boundary changes.
- **Short chains.** Long dependency chains are broken where they can be, since the longest chain sets the earliest possible finish.
- **Groups form a graph, not a queue.** Family tree's groups were a chain. Here, groups that do not depend on each other run together.

`fw validate` rates each group (how many features can start together, longest chain, collisions) and points out the ones that would build slowly, with the reason. The shape serves the app: if a design is naturally sequential, it stays so.

Example:

```text
BG-0 skeleton ─► BG-1 contracts, auth ─┬─► BG-2 catalogue  (4 features, 4 at once) ─┐
     (M0)                              ├─► BG-3 orders     (3 features, 2 at once) ─┼─► M1: you try it
                                       └─► BG-4 admin      (3 features, 3 at once) ─┘
                                           BG-2, BG-3 and BG-4 can run at the same time
```

`/app-build` and `/app-finish` are described in section 6.

### 5.5 `/app-check`: milestone gate

- Full gates, in the background, reported in under 10 lines.
- Checks the exit of each build group in the milestone.
- Starts the app and walks the milestone's exit criteria in a real browser, device or shell. Screenshots for UI.
- You try it. Anything wrong goes through `/app-change`.
- Production: plus security and architecture review of the milestone diff.
- Never fixes on the base branch.

### 5.6 `/app-ship`

- Pre-flight: gates green, your to-dos done, secrets present (by name only), backup where the tier needs it.
- Every deploy asks for your go-ahead, showing what, where and any cost.
- Post-deploy smoke test against the live URL. A failure offers rollback.
- Standard and up: CI does the deploy. The skill sets it up and triggers it.
- Writes one line to `docs/deploy-log.md`. Final milestone adds the tier's launch checklist.

### 5.7 `/app-change`: after the plan exists

| Type | Path |
|---|---|
| Tweak (no behaviour rule changes) | Short fix branch, quick gates, merge |
| Bug | Failing test first, fix, merge |
| Changed rule | Update criteria in affected features, log a decision, then build |
| New feature | New feature file, dependencies, next wave picks it up |
| Design change | ADR superseding the old one, list of affected features, your OK |
| Scale change | Section 3.4 |

### 5.8 `/app-explore`: room to experiment

Great apps are partly discovered. This command is the sandbox for that, available at every tier and stage, even before the brief is finished.

- **How:** say what you are curious about. It opens an `explore/<name>` branch in its own worktree and builds.
- **Free of:** stage order, gates, reviews, criteria, size limits, documents, stack and dependency rules. Any tool, any model, any language. Only the protections in 2.1 apply.
- **Variants:** `--variants 3` builds deliberately different takes in parallel and shows them side by side, with screenshots or numbers.
- **Length:** as long as it stays interesting. You may set a limit; there is none by default.
- **Ends with** a short note in `docs/explore/`: what we learned, and one of *adopt*, *continue*, *park* (kept as a tag) or *drop*.
- **Adopting:** the idea becomes a design decision or a feature, or the code itself is brought in through a normal lane, where it gets tests and review like everything else. Experiments are free; what ships is still proven.

---

## 6. The build engine

### 6.1 The loop

```text
/app-build
  1 fw doctor        tools, clean tree, permissions, no stale lanes          script
  2 fw wave          resume stalled lanes first, then pick the next lanes    script
  3 ask first        groups, lanes, answers the next features need           you (often none)
  4 lanes            one builder agent per lane, own worktree, in parallel   agents
/app-finish
  5 fw merge         sync, known conflicts, gates, merge, clean up           script
  6 conflicts        only what the script could not settle                   model
  7 review           per build group (personal) or already done per lane     agent
  8 fw progress      refresh the status page                                 script
```

`--auto` is **rolling**: as each lane finishes it is merged, and the next ready feature starts in the free place, so fast lanes never wait for the slowest one. A failed lane, unresolved conflict or costly question holds only the features it affects; the rest carry on. It stops when nothing more can start, when the base branch gates fail, or at a milestone for you to try (you can let it run on). Where you approve merges (production), finished lanes wait for your OK while others build. When its own context gets long it stops at a clean point, and a fresh session resumes from git, so quality does not fade in a tired session.

### 6.2 Build groups and lanes (`fw wave`)

- `/app-build` takes the best ready features from **any** group. `/app-build BG-2 BG-4` works on those groups together. Either way, nothing waits for a whole group to finish if its own dependencies are done.
- When a group's last feature merges, its exit is checked and the progress page marks it complete.
- Ready: every dependency is `done` on the base branch, from any group or milestone.
- Order: longest remaining dependency chain, then group.
- **By default, no two lanes share a `touches` entry** (you can override it for a wave). This generalises "one lane per backend context" to any stack.
- Starting lane count from the tier, adjustable per wave. More lanes help only while there are ready features that do not collide; `fw wave` shows that number. Chains of S features in one module may share a lane.
- Model by difficulty: the strongest one for planning, M0, L features and any care mark; a lighter one for routine work. **It moves up by itself** when a builder fails the same gate twice or a reviewer finds a serious design problem. All set in `project.json`; you can put everything on the strongest model.

### 6.3 A lane

The `builder` agent carries the tools this project needs: files, shell and search always, plus documentation lookup, web search, a browser or device to see its own UI, and any project connector named in `project.json`. If a lane needs something more, it runs with the full tool set. It leaves out only tools the work will not use.

**The builder owns the how.** Inside its module it chooses the design, may refactor, may read anything in the repo, and may do better than the notes suggest. If it sees a better idea that reaches beyond its feature, it reports a *proposal* instead of silently settling for less.

1. Branch `feat/<ID>-<slug>` from base, status `in-progress`, commit. (A resumed lane continues its branch.)
2. Start from the feature file and the module's `MODULE.md`, then read whatever else the work needs. Scope and stack rules load by themselves.
3. Think the approach through and sketch it. With a care mark or size L: write it into the feature file first.
4. For each `[test]` criterion: failing test named after it, code, refactor, small commit. For `[measure]` and `[judge]`: build, look or measure, improve, save the evidence.
5. `fw gate quick`, and for UI, look at the running result.
6. Standard and up, or any care mark at any tier: call `reviewer`. `critical` or a trait-owned path also gets `security-reviewer`. The reviewer can be given a *lens* (database, accessibility, performance, language, ML, experience). Fix critical and high findings.
7. Append to `decisions.md`, update `MODULE.md` if its facts changed.
8. Status `done`. Short report: criteria → evidence, gates, assumptions, proposals, open items. Anything long goes to a file it links.

It does not merge, push or take over other features. It settles small questions with a stated default. If a wrong guess would be costly, it stops that part, says why, and the rest of the wave carries on.

### 6.4 Merging (`fw merge`)

Per lane: merge base into the lane → apply hotspot rules → `fw gate quick` → affected tests → merge into base with `--no-ff`. After all lanes (in rolling mode, whenever a group completes): affected tests once on base, then remove worktrees and branches.

| Hotspot | Rule |
|---|---|
| `decisions.md` | `merge=union` in `.gitattributes`; a pre-commit check allows added lines only |
| Generated files | Regenerate |
| Lockfiles | Take base, re-lock |
| Migrations | Timestamped names; a stack-specific command re-points the head |
| Anything else | Script stops on that lane and prints the files; the model resolves or skips it |

Decision entry, with no numbering to clash:

```markdown
## 2026-11-24 · AUTH-02 · Sessions are opaque tokens
Why: … · Chose: … · Instead of: … · Follow-up: …
```

**Teams and large projects:** set `merge` to `pr` and each lane becomes a pull request instead of a local merge, checked by CI and people. State is all in git, so several machines or people can work from the same plan. Very large products can also be split into *tracks* (for example mobile, platform, data) with their own waves.

### 6.5 Gates

Commands are set per stack in `project.json`; the levels are the same everywhere.

| Level | When | Contains | Budget |
|---|---|---|---|
| `quick` | Lane, merge | Format, lint, types, unit tests of touched modules | 2 min |
| `affected` | Merge | Integration tests of touched modules and their dependents | 8 min |
| `full` | `/app-check`, CI, deploy | Everything once, secrets scan, E2E smoke | 20 min |

`fw gate` writes full logs to `.fw/logs/`, prints pass or fail per step plus the first failing tests, and warns when a time budget is exceeded (it never cuts a run short). A missing gate is reported as missing, never as passed.

### 6.6 Where lanes run

| Runner | Starting context | Good | Not so good |
|---|---|---|---|
| **agents** (recommended default) | About 20k expected (reviewers measured 17–24k) | Cheapest, one window, results return by themselves | Lives inside your session; one row on your phone |
| **sessions** | 81–95k measured | Visible and steerable on a remote device, outlives the parent | About four times the starting context |
| **headless** (later) | To be measured | Fresh process per wave, fully unattended loop | Less visible |

Same builder instructions for all. Set `runner` in `project.json`, or `/app-build --sessions` when you want to follow lanes remotely. Interrupted lanes resume from their branch under any runner. `agents` becomes the default only if F0 shows the results are as good as full sessions.

---

## 7. Token design

**The rule: cut waste, not work.**

| We cut | We never cut |
|---|---|
| Unused tools and listings loaded into every call | Any tool, skill or connector a feature actually needs |
| Long logs, repeated reads, generic rule packs | Reading enough code and documentation to be right |
| Documents nobody reads, questions that change nothing | Thinking, design options, questions that matter |
| Model time on mechanical steps a script does better | Strong models on hard, new or important work |
| Detailed plans that go stale | Tests, reviews, real runs, polish rounds, experiments |

Targets below are **signals, not limits**. Nothing is stopped, shortened or downgraded for passing one. A lane that needs 300k tokens to be excellent gets them.

### 7.1 Where the tokens go, and what we do

| Cost | Measured in family tree | Countermeasure | Target |
|---|---|---|---|
| Lane starting context | 81–95k | Agents with the needed tools only | About 25k, more with extra tools |
| Growth inside a lane | Peaks of 125–385k | Sensible feature sizes, quiet gates, targeted reads | Typically under 120k; L features more |
| Always-loaded instructions | Not measured separately | Short `CLAUDE.md` and `scope.md`, detail in linked files | About 2.5k |
| Stack rules | Up to 16k in a full-stack lane | One distilled file per stack, loaded by path, full pack a link away | About 2k per stack |
| Skill and agent listings | About 12k tokens for skills, 6–7k for agents | `disable-model-invocation` on `/app-*`, ECC used by file instead of always listed | Near zero from us |
| Feature plan | About 11 KB | One short file, longer when needed | About 3 KB |
| Orchestrator | Sessions peaked at up to 383k | Scripts do the work; short reports; fresh session per step | About 15k added per wave |
| Planning before code | 27,000 lines | Just-in-time detail | See 3.2 |

Expected effect: swapping the starting context alone (about 88k → 20k) would have removed **roughly a third or more** of the lanes' re-read tokens. That is an estimate from the records; the first build step (F0) measures it.

### 7.2 Quality is protected by

- **Proof before saving.** Each token saving is compared on the same features with and without it (F0, then the pilots). If tests, review findings or your judgement get worse, the saving is dropped.
- **Quality is tracked beside cost:** review findings, rework after merge, bugs found at milestones, criteria reopened. A cheaper wave that causes rework shows up as a loss.
- Every criterion has evidence, checked by script where it can be and by eyes where it cannot.
- A reviewer with fresh eyes on the diff, never the author.
- Strong models where work is hard, new or important, moving up on their own when a lighter one struggles.
- Real runs at every milestone, and polish rounds on the signature.
- Short files that are always current, instead of long ones that go stale.

### 7.3 Keeping it honest

`fw cost` reads local transcripts and reports tokens by feature, wave and stage against the targets. It shows quality next to cost and flags the worst waste. It never blocks anything. No tokens used.

---

## 8. How ECC is used

In family tree, ECC shaped planning (PRD, glossary, ADRs, hexagonal design, legacy spec mining, architect review), gave rule packs, and in the build was mainly two reviewer agents (62 and 20 runs). Its skills and agents were also listed in every session.

**Approach: ECC as a library, not always on.**

The whole ECC library (and any other skill or plugin you have) stays available at every stage. The table is the usual use.

| Stage | ECC piece | How it reaches the project |
|---|---|---|
| Discovery | `spec-miner` | Read on demand for rebuilds |
| Brief | `plan-prd` ideas | Distilled into the `/app-start` question set |
| Design | `architecture-decision-records`, `hexagonal-architecture`, `contract-first`, `api-design`, `deployment-patterns` | Opened by file path only when the design needs one |
| Design review | `architect` | Run once, standard and up |
| Stack rules | `rules/<language>` packs | Distilled once, with your preferences, into `stack-*.md` |
| Build | `tdd-workflow` | Distilled into the builder agent |
| Review | `code-reviewer`, `security-reviewer` | Trimmed copies in `.claude/agents/` (ECC is MIT licensed; notice kept) |
| Any specialist need | Any ECC skill or reviewer (performance, accessibility, database, ML, language, motion, domain) | Opened by path as a skill, or given to `reviewer` as a lens |
| Audit | `harness-audit`, `security-scan` | Run once on the framework itself, then per release |

- The framework works without ECC installed. With it, design is richer.
- Project settings turn the ECC plugin off by default so builds do not carry its listing or its hooks. One setting turns it back on for a project that benefits from it. **To verify in F0:** that a project-level `enabledPlugins: false` overrides your user-level `true`. If not, disable it per project through the plugin command.

---

## 9. Progress tracking

Family tree's page was good, but it refreshed only when `/wave-finish` ran. Here, two views come from one generator (`fw progress`), with no model-written content:

1. **Live, on your machine:** `fw progress --serve` opens a local page that re-reads git every few seconds. Lanes, commits and criteria covered appear as they happen. Zero tokens.
2. **Snapshot, anywhere:** a private artifact at one stable link, republished at each stage change, wave start and wave finish.

Shows: stage, milestones and the build group map (done, running, ready, waiting), features by status, lanes in flight with last commit time (a stalled lane stands out), next wave, **your to-dos and open questions**, gate health, tokens per wave. The family tree page's design is the starting template.

poc: just the checklist by default; the page is there if you want it.

---

## 10. Guardrails

Guardrails protect your work and accounts. They are not there to decide what you may build. Enforced by git or the harness where possible, not by asking nicely.

| Rule | Enforced by |
|---|---|
| On the main line, no app code before the plan is approved | Claude hook reading `project.json` (the only hook). Off for poc and `explore/*`, and you can lift it any time with `fw stage --unlock` |
| `decisions.md` only gains lines | Git pre-commit |
| No secrets, no non-UTF-8 docs | Git pre-commit |
| Commit format; only docs and chores directly on base | Git commit-msg |
| No force push or hook bypass; no reading of secret files (hard reset asks) | Permission rules |
| Old prototype is read-only | Permission deny rules, added at intake |
| Dependency sanity; stage order (skippable with a logged reason); file sizes as warnings | `fw stage`, `fw validate` |
| Nothing pushed, deployed or bought without your yes | Skill rule + ask permission |

On `explore/*` branches only the protections from 2.1 stay on. All of these prevent accidents; they are not a security boundary. The hooks come with tests for one allowed and one blocked case each.

---

## 11. Repo layout

```text
app_framework/
├─ README.md                     quick start (1 page), links to the guide first
├─ GUIDE.md                      which skill, when, in what order (4.4)
├─ CLAUDE.md                     short: how to work here, filled in by /app-start
├─ project.json                  created by /app-start (below)
├─ fw.cmd / fw                   launchers for the CLI
├─ .claude/
│  ├─ settings.json              permissions, stage hook, plugin and worktree settings
│  ├─ skills/app-*/SKILL.md      10 short commands
│  ├─ agents/                    builder, reviewer, security-reviewer, architect
│  ├─ hooks/stage_gate.py
│  └─ rules/                     generated: scope.md, stack-*.md
├─ .githooks/                    pre-commit, commit-msg
├─ framework/
│  ├─ HANDBOOK.md                how and why it works, for people
│  ├─ LESSONS.md                 section 1 of this plan, growing with each project
│  ├─ fw/                        the CLI (Python, standard library only)
│  ├─ profiles/                  poc, personal, standard, production
│  ├─ traits/                    accounts, sensitive-data, payments, public, ai, i18n, yours
│  ├─ stacks/                    recipe per known stack: skeleton, gates, hotspots
│  ├─ deploy/                    playbook per hosting shape
│  ├─ templates/                 brief, architecture, deploy, MODULE, decisions, feature, adr
│  ├─ progress.html
│  └─ tests/
└─ docs/                         your project's docs, created as you go
   ├─ brief.md  architecture.md  deploy.md  plan.md
   ├─ adr/  explore/
   └─ modules/<module>/{MODULE.md, decisions.md, features/<ID>-<slug>.md}
```

- **Module docs sit in `docs/modules/`**, not beside the code as in family tree, because a vertical-slice module often spans an API folder and a UI folder.
- **Stacks are recipes, not boilerplate.** They say how to create a skeleton with current official tools, so nothing rots. Start with the ones you use (FastAPI + React, Next.js, Python CLI or service, Android). Any other stack works: `/app-design` writes a recipe, which you can keep.
- **Framework updates:** `fw upgrade` fetches the `framework` remote and updates framework-owned paths only, showing the diff first.
- **Improving it:** at the end of a project, `/app-ship` offers to add what was learned to `LESSONS.md` and your preferences.

`project.json`:

```json
{
  "name": "my-app",
  "tier": "personal",
  "traits": ["accounts", "i18n"],
  "stage": { "M1": "build", "M2": "design" },
  "base": "main",
  "dials": { "modules.sync.tests": "production" },
  "signature": ["instant, offline-first editing"],
  "lanes": { "start": 3, "runner": "agents", "merge": "local", "tools": ["docs", "browser"] },
  "models": { "plan": "opus", "routine": "sonnet", "care": "opus", "escalate": true },
  "modules": { "auth": ["apps/api/auth/**", "apps/web/auth/**"] },
  "gates": { "quick": ["…"], "affected": ["…"], "full": ["…"] },
  "hotspots": [{ "glob": "**/openapi.yaml", "do": "regenerate", "run": "…" }],
  "progressUrl": null
}
```

**CLI (`fw`)**: `doctor`, `stage`, `validate`, `wave`, `merge`, `gate`, `progress`, `cost`, `guide`, `upgrade`. All print short text, force UTF-8 (Windows encoding errors hit family tree more than once), and run the same on Windows, macOS and Linux.

---

## 12. Building the framework

| Step | Deliver | Done when |
|---|---|---|
| **F0 Measure** | A throwaway repo testing the assumptions below, **and the same 3 features built both ways** (lean lane against full session) | Numbers and quality side by side, defaults chosen on quality first |
| **F1 Core** | `fw` (`stage`, `validate`, `wave`, `gate`, `merge`, `doctor`), git hooks, stage hook, templates, tests | Tests pass on Windows; a fake project with 2 build groups and 3 lanes merges, including a `decisions.md` overlap and a conflict it must refuse |
| **F2 Planning** | `/app-start`, `/app-design`, `/app-plan`, profiles, traits, deploy playbooks, first stack recipes | Every skill starts well with no arguments; four dry runs (poc, personal, standard, and one unusual idea such as a game or an ML tool) give plans you would approve, with no rule in the way |
| **F3 Building** | Builder and reviewer agents, `/app-build`, `/app-finish`, `/app-check`, `/app-explore`, resume | Two build groups run together in 3 rolling lanes, unattended; a killed lane resumes; a 3-variant experiment runs before any plan exists and one variant is adopted |
| **F4 Visibility** | `fw progress` (live + snapshot), `fw cost`, `/app-status`, `GUIDE.md` and `fw guide` | Page matches git; cost matches transcripts; you can find the right skill for any scenario from the guide alone |
| **F5 Ship and change** | `/app-ship`, `/app-change`, scale change, `fw upgrade` | One real deploy and one rollback |
| **F6 Pilot** | One poc, one personal app, and one that is not a web app; fixes; handbook; tag `v1` | You judge the results at least as good as family tree; every rule that got in the way removed or loosened; then targets in 7.1 met or revised |

Order: F0 → F1 → (F2 and F3 in parallel) → F4 → F5 → F6. F1 to F3 already give a usable framework.

**F0 checks** (each has a fallback):

| Assumption | Status | Fallback |
|---|---|---|
| A builder agent carrying only needed tools starts near 20k | Reviewers measured 17–24k; docs don't say `tools` shrinks context | Headless runner |
| Lean lanes build as well as full sessions | **Not measured** | Full tool set, `sessions` runner, stronger models |
| `isolation: worktree` can start from the base branch | Documented: `worktree.baseRef: "head"` | `fw` creates the worktree |
| A builder can call the reviewer | Documented: nested agents, up to 3 levels | Orchestrator calls it |
| `disable-model-invocation` hides a skill from context | Documented | Fewer, shorter descriptions |
| Project setting can switch ECC off | **Not confirmed** | Plugin command per project |
| Background agents survive long builds and usage limits | Unknown | `sessions` runner; resume from branch |

**Risks**

| Risk | Answer |
|---|---|
| The framework itself becomes overkill | Principle 10; poc skips nearly all of it |
| A rule holds back a great idea | Rule kinds in 2.1, dials, `/app-explore`, builder proposals; `fw` logs each override, and a rule overridden often is loosened in the framework |
| Freedom turns into sloppiness | Experiments are free, but what reaches the main line still needs evidence and review |
| Short feature files lose important detail | Sizes are only a default; `Notes` for what cannot be guessed; care marks and L features get a written approach; `/app-check` catches the rest |
| Parallel lanes still clash | `touches`, parallel-safe layout, script refuses rather than guesses |
| Claude Code features change | Runner is a setting; core is plain Python and git |
| Unfamiliar stack | M0 skeleton proves stack and gates before any parallel work |

**Left out of the framework by default** (a project can add any of them)**:** separate PRD, catalogue, roadmap and coverage documents; a per-feature planning command; shell-parsing guards; code boilerplate; a knowledge graph of the codebase (it would go stale under parallel lanes); issue-tracker sync.

---

## 13. Decisions for you

| # | Question | Recommendation |
|---|---|---|
| 1 | Four tiers (poc, personal, standard, production) plus traits? | Yes |
| 2 | Default lane runner | `agents` if F0 shows equal quality, with `--sessions` when you follow from your phone |
| 3 | ECC as a library, off by default during builds, one setting to switch on | Yes |
| 4 | Preferences remembered across projects in your home folder | Yes |
| 5 | Module docs in `docs/modules/` instead of beside the code | Yes |
| 6 | First stack recipes | FastAPI + React, Next.js, Python service or CLI, Android |
| 7 | Name | Keep `app_framework` until `v1` |
| 8 | Default model mix | Strongest for planning, M0, L features and care marks; lighter for routine work, moving up on its own. Or strongest for everything |
