# App framework (the framework itself)

In a project made from it, `/app-start` replaces this file.

- What it is: `README.md`. How it works: `framework/HANDBOOK.md`. Design: `PLAN.md`, `F7-PLAN.md`.
- Code: `framework/fw/` (Python 3.11+, standard library only). Commands: `.claude/skills/app-*`, agents: `.claude/agents/`.
- Tests: `python -m unittest discover -s framework/tests` (about 4 minutes). New behaviour comes with a test; a bug found in use becomes a line in `framework/LESSONS.md`.
- After changing a skill: `python framework/fw guide`.
- Never push or tag without the user's yes.
