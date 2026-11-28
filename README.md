# App framework

Clone it to start any project. Claude Code commands take you from idea, to design and deployment plan, to a parallel build, to shipping. Depth adapts to the scale you pick.

**[GUIDE.md](GUIDE.md) says which command to run when.** Start there.

```powershell
git clone <framework-url> my-app
```

Open Claude Code in `my-app` and run `/app-setup` once: it gives the copy your new app's repository as `origin` (or none), keeps the framework's address only for `fw upgrade` and blocks pushes to it, and turns on the safeguards. Then `/app-start`. Nothing is pushed.

Needs: git 2.35+, Python 3.11+, Claude Code. Check with `fw doctor` (`.\fw.cmd doctor` in PowerShell, `./fw doctor` elsewhere).

- `GUIDE.md`: the commands, scenarios, what to do when stuck
- `framework/HANDBOOK.md`: how it works and why
- `framework/LESSONS.md`: what earlier projects taught
- `PLAN.md`, `F0-RESULTS.md`: how the framework itself was designed and measured (not copied into your project)
- Tests of the framework: `python -m unittest discover -s framework/tests`
