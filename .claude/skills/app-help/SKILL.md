---
name: app-help
description: Advice on using the framework. Say what you want or ask where things stand; get the commands to run, in order, ready to paste.
disable-model-invocation: true
---
# /app-help

The adviser. It reads, it never acts: no command is run, no file changes. Anything typed after the command is the question.

## Inputs
- **Finds by itself:** where the project stands (stage, lanes, gates, what waits for the user), what each command needs (`GUIDE.md`).
- **Needed:** nothing. With no question it reports where things stand and what comes next.
- **Helpful:** what they want done ("add CSV export for admins", "make it look calmer"), a question ("how do I change hosting?"), or what went wrong ("a lane is stuck", "the gate is red").

## Steps
1. **Read cheaply.** `GUIDE.md` (the routing table, and each command's Needed and Helpful inputs). No `project.json`: a fresh copy, so `/app-setup` if `CLAUDE.md` is still the framework's own and there is no `framework` remote, then `/app-start`. Otherwise `python framework/fw stage`, `python framework/fw wave`, `python framework/fw progress --text` and `git status --short`. Read other files only when the question names them (a feature ID, a module, a file). Never read app code.
2. **Blockers first.** Before the goal: base red, a dirty tree, stalled lanes, lanes still running, approvals, `[judge]` verdicts or `## Questions` waiting for the user. If one would stop the first command, the advice starts with clearing it.
3. **Advise.** A numbered sequence, as short as the goal allows. Each step has:
   - the line to paste in its own code block: the command with arguments that already answer what it would ask, from what the user said (`/app-change new feature: export reports as CSV, admins only`, `/app-build BG-4 --lanes 2`);
   - `/clear` before it or not (yes when the step before it was long; state is in files);
   - what it will ask, so the answers are ready, and what the user has when it ends.

   Shell commands (`python framework/fw …`, git) in their own code blocks, one command per block. Where the answer is an edit, not a command (a dial or a lane count in `project.json`), give the exact edit. Where two routes fit, give the better one and one line on the other.
4. **Status** only when asked, or when it changes the advice: under 12 lines, stage per milestone, done and left, lanes (stalled first), what waits for the user, red gates.
5. **Invent nothing.** Every command and flag printed exists in `GUIDE.md`, a skill's own text or `python framework/fw <command> --help`; check the help when unsure. When the framework has no way to do what was asked, say so plainly and name the closest command.

## Ends with
The commands in order, ready to paste, and the first one named again in one line. Nothing is run.
