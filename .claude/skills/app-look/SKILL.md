---
name: app-look
description: Choose the look from real mockups, before the plan. Run again to change it later.
disable-model-invocation: true
---
# /app-look

The user chooses what the app looks like from pages they can open, not from descriptions. Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** `docs/brief.md` (who uses it, signature, constraints), `docs/architecture.md` (platform, stack, screens), the look part of `~/.claude/app-framework/preferences.md`, an existing `docs/design/`. No brief: `/app-start` first, and stop. No architecture (and not poc): `/app-design` first. Nothing people see (an API, a library, a job): say so and name `/app-plan`.
- **Needed:** the user's pick.
- **Helpful:** sites, apps or screenshots they like, brand colours, fonts or logo, what they dislike, light, dark or both.

Ask in one round before working, only what is missing. "You decide" is fine.

Constraints in the brief bind. Read `framework/guides/design.md` and `framework/guides/interface.md` first.

## Already chosen: what kind of change?
`docs/design/system.md` exists, so this is a change. Ask which:

| Change | Do |
|---|---|
| A whole new look | Steps 1 to 7. The current look (`docs/design/chosen/`) is one of the options, so the user compares against it |
| One screen or area | Steps 2 to 7 for that screen only, two or three variants inside the current system |
| A kind of screen the system does not cover | Mock it in the current system, then add its rules to `system.md` |
| A tweak (a colour, a font, a radius) | Not this command: `/app-change` as a tweak, editing `docs/design/tokens.css` |

## Steps
1. **Direction brief**: the five lines from the design guide (the job, who returns and what they scan for, tone in two concrete words, one memorable idea, constraints), from the brief and the answers.
2. **Screens to mock**: the signature screen and one ordinary working screen (a list, a form, settings). Real content, long and short: no lorem ipsum, no "John Doe".

   | Tier | Directions | Screens each | Extra |
   |---|---|---|---|
   | personal | 2–3 | 1 | |
   | standard | 3 | 2 | |
   | production | 3 | 2 | the empty and error state of one screen |

3. **Directions** that differ in structure (layout, density, type, tone), not only in colour. One folder each, `docs/design/<letter>-<slug>/` (`a-calm/`, `b-dense/`):
   - one static `.html` file per screen, named by screen (`home.html`, `orders.html`), with its CSS inline or in one file beside it. No build step and nothing fetched from the network: system fonts, or font files in the folder.
   - tokens as CSS variables under `:root`, with dark values under `[data-theme="dark"]`. Each page starts with `<script>document.documentElement.dataset.theme = new URLSearchParams(location.search).get("theme") || "light"</script>`, so the comparison page can switch it.
   - a phone and a desktop layout (media queries), and every control in its rest and focus state.
   - a `note.md` of three lines: the idea, who it suits, the risk.

   The platform sets the frame: a native phone app is mocked at phone size in its own idiom, a game as a scene with its interface, a terminal app as monospace text. Mockups show the look and the layout, not the code style of the stack.
   Standard and up: one agent per direction, all started in one message, each given only the direction brief, its letter and slug, the rules of this step, and the two guides, so the directions do not drift toward each other. Below standard, make them here.
4. **Look before showing**: `python framework/fw look --shots`, then open every picture in `.fw/look/` with Read. Against the guides: one thing first on each screen, not the default look, contrast 4.5:1 for text, both themes designed, nothing cut off on the phone. Fix the three weakest things per direction and take the pictures again.
5. **Show**: `python framework/fw look` writes `docs/design/compare.html` and prints its address. Ask the user to open it in a browser (in the Claude desktop app, the browser pane; `--open` opens the default browser). Give each direction in one line with your honest favourite and why, and the strongest point of the others.
6. **Choose**: one direction, a mix ("B's layout with A's colours"), or another round. Round two is two or three variations of what they leaned toward, in new folders, shown the same way. Three rounds by default; then say what is still undecided and suggest a default.
7. **Checkpoint**: show what will be written. Get a yes.

## Writes, after the yes
- `docs/design/chosen/`: the chosen pages, merged as agreed and cleaned up, with the tokens as they will be used. The other directions move to `docs/design/explored/` (on a change, the old `chosen/` moves there as `explored/<date>-previous/`). Rerun `python framework/fw look` so `compare.html` shows what is current.
- `docs/design/tokens.css`: the tokens alone, the single source. The design-foundation feature translates them into the stack (Tailwind config, theme file, `ThemeData`, …).
- `docs/design/system.md` from `framework/templates/design-system.md`: direction, tokens with roles, type, spacing, radius, motion, components, states, words, do and don't, the screens in `chosen/`. About 150 lines at most.
- `.claude/rules/design.md`, about 15 lines, with `paths:` front matter for the interface files of this stack (for example `src/**/*.{tsx,css}`, `lib/**/*.dart`): use the tokens, never loose values; follow `docs/design/system.md`; compare with `docs/design/chosen/`. If writing there is refused, link `system.md` from `CLAUDE.md` instead, and say so.
- A decision entry in `docs/decisions.md` (an ADR in `docs/adr/` from standard up): the choice, what was rejected and why. On a change, a new entry that supersedes the old one.
- On a change after the plan: list the features with screens that the change affects (from their `touches`, or by searching the code for the old values). Add one restyle feature per module to `docs/plan.md` with a `[judge]` criterion "matches `docs/design/system.md`", then `python framework/fw validate`. Old features stay `done`: the restyle is new work.
- `git add -A`, commit `docs: look`.

Run commands from the project folder, plainly (no `cd …  &&` in front: that needs approval). Write files with Write and Edit, not through the shell.

## Ends with
What was chosen, in two lines, and where it lives. Next: `/app-plan` (before the plan), `/app-build` (a restyle was planned), or nothing. `/clear` first is fine.
