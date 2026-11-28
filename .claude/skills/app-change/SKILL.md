---
name: app-change
description: A new idea, changed rule, bug, architecture change or scale change after planning.
disable-model-invocation: true
---
# /app-change

Anything typed after the command is an answer already given.

## Inputs
- **Finds by itself:** affected features, decisions, code.
- **Needed:** what should change.
- **Helpful:** urgency, an example of the wrong behaviour.

## Steps
Say which kind it is and what it will touch, from evidence (`framework/guides/change.md`, the impact part); ask only if that is unclear or costly. Run `python framework/fw lens --files <files> --kind bug` (or `change`) and read all it prints. After the fix, `reviewer` on the branch; `critical` areas two, as in `.claude/agents/builder.md`. When done, compare the diff with that list.

| Kind | Path |
|---|---|
| Tweak (no behaviour rule changes) | Branch `fix/<slug>`, change, `fw gate quick`, merge with `--no-ff` |
| Bug | Branch, failing test first that names the feature if there is one, fix, gate, merge |
| Changed rule | Update criteria in the affected features, set them to `planned`, log the decision, `/app-build` |
| New feature | New feature file and group in `docs/plan.md`, `fw validate`; the next wave picks it up |
| Architecture change | ADR (or decision entry) superseding the old one, list of affected features, the user's OK, then as above |
| Look change (more than a tweak) | Say `/app-look` does this: it mocks the options against the current look and plans the restyle. A tweak (one colour, font or radius) is a tweak here: edit `docs/design/tokens.css` and `system.md` |
| Refactor (behaviour stays) | `framework/guides/change.md`: pin behaviour with tests where thin, small green steps on a branch, no behaviour change in the same commit |
| Scale | `python framework/fw scale <tier>` shows the gap. Turn it into ordinary features with the user, then `python framework/fw scale <tier> --apply` after their OK |

- A lane already building an affected feature: tell the user; let it finish or stop it, their choice.
- Scale from poc: ask per area keep, harden or rewrite. What was one page becomes brief, architecture and plan through the usual commands.
- `decisions.md` files only gain lines: a reversal is a new entry.
- Commit what you wrote before ending (`docs: …` on base for plans and decisions, so `fw wave` sees them), and delete merged fix branches with `git branch -d`.
- Criteria are changed in the open. Never weaken one to make a failing feature pass.

## Ends with
What changed, what waits for a build, next command.
