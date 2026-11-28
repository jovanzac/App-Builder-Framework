# F8: the look, and an adviser

Status: BUILT, 2026-11-28. Decisions taken: the name `/app-look`, `/app-status` renamed to `/app-help`, one agent per direction from standard up. Not yet used on a real project.

## Where things stand

- Visual design exists, but only as one line in `/app-design` (A.4): "two or three directions with a real sample each, then tokens, in `docs/design/`". Nothing says what a mockup is, how the user gets to see the options, how many rounds there are, or where the choice is written.
- Builders never get the choice. `fw lens` prints `guides/design.md` only when a feature mentions words like "look" or "theme". The evaluator judges against the brief and its own taste, not against the look the user picked.
- `/app-change` has a "Design change" row, but it means architecture.
- A poc never chooses a look at all.
- `/app-status` already answers how-do-I questions from `GUIDE.md` and names the next command. That is most of an adviser.

## Part 1: `/app-look`, choosing the look

### Where it goes

```text
/app-start ─► /app-design ─► /app-look ─► /app-plan ─► /app-build …
                              only if people see something
```

It is a command of its own, not a third checkpoint in `/app-design`:

- **After the stack.** The stack decides what the mockups have to respect: web, native phone, terminal, game canvas, and the component library.
- **Before the plan.** M0 can then carry the design foundation (tokens and base components), and `[judge]` criteria can point at the chosen mockup.
- **In a fresh session.** Mockups are the most token-heavy part of design and take rounds. Keeping them apart keeps the architecture talk out of that context.
- **It can be run again.** Running it again is how the look changes later (Part 2).

There is no new stage, so the stage machine stays as it is. `/app-plan` gets a precondition like the one it has for architecture: if the app has screens (`run` in `project.json`, or the architecture names screens) and there is no `docs/design/system.md`, it says `/app-look` comes first, or skips it with a logged reason. When there are screens, `/app-design` ends with `Next: /app-look`.

**poc:** no mockups. The playback offers three directions, one line each, and the chosen line goes into the brief. If the poc grows, `/app-look` runs then.

### What it does

- **Finds by itself:** the brief (who uses it, signature, constraints), the architecture (platform, stack), the `look` part of preferences, and an existing `docs/design/`.
- **Needed:** the user's pick.
- **Helpful:** references they like (sites, apps, screenshots), brand assets, what they dislike, light or dark.

1. **Direction brief.** The five lines from `guides/design.md`, taken from the brief. One round of questions, only for what is missing.
2. **Screens to mock:** the signature screen and one ordinary working screen (a list, a form, settings), with real content, long and short. How many depends on the tier:

   | Tier | Directions | Screens each | Extra |
   |---|---|---|---|
   | personal | 2–3 | 1 | |
   | standard | 3 | 2 | |
   | production | 3 | 2 | the empty and error state of one |

3. **Directions** differ in structure (layout, density, type, tone), not just in colour. Each one:
   - is static HTML and CSS in `docs/design/<a|b|c>-<slug>/`, with no build step and nothing fetched from the network;
   - has its tokens as CSS variables at the top, a phone and a desktop layout, and light and dark;
   - comes with a three-line note: the idea, who it suits, the risk.

   Standard and up: one agent per direction, in parallel, each given only the direction brief and its own seed, so the three do not drift toward each other. Below that, they are made in-session.
4. **Self-check before showing.** `fw shot` each one at 390x844 and 1280x800 and read the pictures. Check them against the "not the default look" list and the 4.5:1 contrast floor. Fix the three weakest things.
5. **Show.** `fw look` writes `docs/design/compare.html`: all directions side by side at phone and desktop width, with a light/dark switch. It then prints the command to open it (in the desktop app, the browser pane). The user looks at the real pages, not a description.
6. **Choose.** The user picks one, mixes ("B's layout, A's colours"), or asks for another round. Round two is two or three variations of the pick. Three rounds by default. "You decide" is fine.
7. **Writes, after the yes:**
   - `docs/design/system.md` from a new `templates/design-system.md`: the direction, tokens with their roles, type scale, spacing, radius, motion, component rules (buttons, inputs, lists, navigation, dialogs), states, do and don't, and links to the chosen mockups. About 150 lines at most.
   - `docs/design/tokens.css` as the source of truth. M0 translates it into the stack (Tailwind config, Flutter `ThemeData`, …).
   - The chosen mockup goes in `docs/design/chosen/` and the others stay in `docs/design/explored/`.
   - `.claude/rules/design.md` with `paths:` for interface files, pointing at `system.md`, so any session editing UI loads it. This is the same pattern as the stack rules.
   - A decision entry (an ADR from standard up). Commit `docs: look`.

### Wiring into the rest

- **`/app-plan`.** When `system.md` exists, M0 gets a *design foundation* feature: tokens in the stack, base components, one page showing them all. Every feature with screens gets a `[judge]` criterion: matches `docs/design/system.md`, compare with `docs/design/chosen/<screen>.html`.
- **builder.** The rule file loads for UI paths. `fw lens` also prints `system.md` whenever it prints `design` or `interface`.
- **evaluator.** Judges against `system.md` and the chosen mockup, not only taste.
- **`/app-check`.** Shows each `[judge]` item next to the mockup it claims to match.
- **`GUIDE.md`.** The row "Pick between several looks" points to `/app-look`.

## Part 2: changing the look later, no separate command

Run `/app-look` again. It finds `system.md` and asks what kind of change it is:

| Change | What happens |
|---|---|
| A whole new look | Directions again, with the current look as one of the options so it is a real comparison |
| One screen or area | Variants of that screen inside the current system |
| A kind of screen the system does not cover | The system is extended, with mockups for the new kind |
| A tweak (one colour, one font) | Not this command: `/app-change` as a tweak, editing `tokens.css` |

After the pick:

- `system.md` gets a new version, and a decision entry supersedes the old one.
- The affected features are listed from their `touches` and UI paths.
- A restyle feature per module goes into `docs/plan.md`, and `/app-build` builds it.

Because the tokens are central from M0, most restyles are a token change plus a pass over the base components, not a rewrite of every screen. That is the reason to insist on tokens early.

In `/app-change`: a new row, **Look change** → `/app-look`. The current "Design change" row becomes **Architecture change**.

## Part 3: the adviser, `/app-help`

**Grow `/app-status` into it and rename it, rather than add a twelfth command.** It already reads the state and names the next command. Two commands that both answer "what now?" would themselves need advice. `/app-help` is what people type when they are lost. With no question, it reports the status as `/app-status` does today.

- **Input:** anything typed after the command, such as a goal ("add CSV export for admins"), a question ("how do I change hosting"), a problem ("a lane is stuck") or "where are we". Nothing is required.

1. **Read cheaply:** `fw stage`, `fw wave`, `fw progress --text`, `git status -s`, and `GUIDE.md` (the routing table, and each command's Needed and Helpful inputs). Other files only when the question names them, such as a feature ID. With no `project.json`, it is a fresh copy: `/app-setup`, then `/app-start`.
2. **Blockers first:** a red base, stalled lanes, approvals or `[judge]` verdicts waiting, open `## Questions`. Then the goal.
3. **Answer** with a numbered sequence. Each step gives:
   - the exact line to paste, with arguments that already answer that command's Needed inputs (`/app-change new feature: export reports as CSV, admins only`);
   - whether to `/clear` first;
   - what the command will ask, so the answers are ready;
   - what you will have after it.

   Shell commands (`python framework/fw …`) go in their own code blocks. When the answer is an edit rather than a command (a dial in `project.json`), it gives the exact edit. Status goes in at most 8 lines, and only when it was asked for or changes the advice.
4. **It only reads.** It runs no skill and changes no file. The commands are user-run (`disable-model-invocation`), so it prints them.
5. **It invents nothing.** Every command and flag it prints must exist in `GUIDE.md` or `fw --help`. When the guide does not cover something, it says so and names the closest command.

For pasted arguments to work everywhere, every skill gets the line app-start and app-setup already have: *anything typed after the command is an answer already given*.

## Changes

**Code** (standard library, with tests):
- `fw look`: builds `docs/design/compare.html` from the direction folders; `--open` opens it.
- `fw shot`: accept a local file (`fw shot docs/design/a-calm/home.html out.png`), if `take()` does not already handle it.
- `fw lens`: add `docs/design/system.md` when the design or interface lens fires and the file exists.
- `report.py`: `ORDER` gains `look` and renames `status` to `help`.
- New test: every command and `fw` subcommand named in `GUIDE.md` exists, since the adviser is only as right as the guide.

**Skills and docs:**
- New: `app-look`, `templates/design-system.md`.
- `app-status` becomes `app-help`.
- Edited: `app-design` (A.4 becomes "name the screens and the platform; next `/app-look`"), `app-plan`, `app-change`, `app-start` (poc direction line), `app-check`, `builder.md`, `evaluator.md`.
- Then `GUIDE.md`, `HANDBOOK.md`, `README.md` and `PLAN.md`, and `fw guide`.

About a day: mostly skill text, plus small code. Tests take about 4 minutes.

## Decisions for you

1. **The name `/app-look`.** Alternatives: `/app-style`, `/app-ui`.
2. **Rename `/app-status` to `/app-help`, or keep the old name** and widen it.
3. **One agent per direction from standard up.** The directions differ more, but that step costs about three times the tokens. The other way is always in-session.
