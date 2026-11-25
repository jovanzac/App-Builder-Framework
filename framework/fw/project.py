"""fw stage and fw doctor."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from fw.core import (Stop, features_at, features_in_tree, git, lanes, load_plan,
                     load_project, log_decision, main_checkout, run_git, save_project)
from fw.planning import check

STAGES = ["start", "design", "plan", "build", "check", "ship"]


# ---------- stage ----------

def missing_outputs(root, p, milestone, stage):
    """What still has to exist before this stage can be left."""
    def need(*paths):
        return [x for x in paths if not (root / x).exists()]
    poc = p["tier"] == "poc"
    if stage == "start":
        return need("docs/brief.md", ".claude/rules/scope.md")
    if stage == "design":
        return [] if poc else need("docs/architecture.md", "docs/deploy.md")
    if stage in ("plan", "build"):
        if poc:
            return []
        out = need("docs/plan.md")
        groups, _, _ = load_plan(root)
        mine = [f for f in features_in_tree(root)
                if groups.get(f.group, {}).get("milestone") == milestone and f.status != "dropped"]
        if not mine:
            out.append(f"features for {milestone}")
        if stage == "plan":
            out += [f"fix: {e}" for e in check(root, p)[0][:5]]
        else:
            out += [f"{f.id} is {f.status}" for f in mine if f.status != "done"]
        return out
    return []


def cmd_stage(root, p, args):
    m = args.milestone or "M0"
    if not re.fullmatch(r"M\d+", m):
        raise Stop(f"not a milestone: {m}")
    if args.unlock or args.lock:
        p["unlocked"] = bool(args.unlock)
        save_project(root, p)
        print("stage lock " + ("lifted" if args.unlock else "on"))
        return 0
    # once one milestone is designed, the next ones begin at planning
    begun = any(s not in ("start", "design") for s in p["stage"].values())
    stage = p["stage"].get(m, "plan" if begun else "start")
    if stage not in STAGES:
        raise Stop(f"unknown stage '{stage}' for {m}")
    if not args.advance:
        for name, s in sorted({**{m: stage}, **p["stage"]}.items()):
            gaps = missing_outputs(root, p, name, s)
            print(f"{name}: {s}" + (f"  still needs: {'; '.join(gaps)}" if gaps else "  ready to advance"))
        return 0
    if stage == STAGES[-1]:
        raise Stop(f"{m} is already at the last stage")
    gaps = missing_outputs(root, p, m, stage)
    if not args.skip:
        if gaps:
            raise Stop(f"{m} cannot leave '{stage}': " + "; ".join(gaps), 1)
        if not args.approved:
            raise Stop(f"{m}: '{stage}' needs the user's OK (then pass --approved)", 1)
    elif not args.skip.strip():
        raise Stop("--skip needs a reason")
    else:
        log_decision(root, f"{m} · skipped the rest of '{stage}'", args.skip)
    p["stage"][m] = STAGES[STAGES.index(stage) + 1]
    save_project(root, p)
    print(f"{m}: {stage} -> {p['stage'][m]}")
    return 0


# ---------- doctor ----------

def trusted(root):
    """True, False, or None when it cannot be told."""
    try:
        data = json.loads((Path.home() / ".claude.json").read_text(encoding="utf-8"))
        entry = data.get("projects", {}).get(Path(root).as_posix())
        return bool(entry and entry.get("hasTrustDialogAccepted"))
    except (OSError, ValueError, AttributeError):
        return None


def live_call(root):
    """F0: 'auth status' can say logged in while calls fail, so make a real one."""
    exe = os.environ.get("CLAUDE_CODE_EXECPATH") or shutil.which("claude")
    if not exe:
        return False, "claude not found"
    try:
        r = subprocess.run([exe, "-p", "Reply with exactly: ok", "--model", "haiku", "--tools", ""],
                           cwd=root, capture_output=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=120)
    except subprocess.TimeoutExpired:
        return False, "no answer in 120s"
    return r.returncode == 0, (r.stdout or r.stderr).strip()[:120]


def cmd_doctor(root, _, args):
    bad = 0

    def line(ok, what, fix="", hard=True):
        nonlocal bad
        if not ok and hard:
            bad += 1
        print(f"{'ok  ' if ok else 'FAIL' if hard else 'note'} {what}" + (f": {fix}" if not ok and fix else ""))

    line(sys.version_info >= (3, 11), "python 3.11+", sys.version.split()[0])
    v = tuple(int(x) for x in re.findall(r"\d+", git("--version"))[:2])
    line(v >= (2, 35), "git 2.35+", "update git")
    main = main_checkout(root)
    line(run_git("config", "user.email", cwd=root).returncode == 0, "git identity", "set user.name and user.email")
    hooks = run_git("config", "core.hooksPath", cwd=root).stdout.strip()
    if hooks != ".githooks" and args.fix:
        git("config", "core.hooksPath", ".githooks", cwd=root)
        hooks = ".githooks"
    line(hooks == ".githooks", "git hooks on", "run fw doctor --fix")
    line((main / ".claude/settings.json").exists(), "claude settings installed",
         "copy framework/templates/settings.json to .claude/settings.json", hard=False)
    line(trusted(main) is not False, "folder trusted by Claude Code",
         "open it once interactively; headless lanes ignore permissions.allow until then", hard=False)
    if args.live:
        ok, text = live_call(root)
        line(ok, "live model call", text)
    try:
        p = load_project(main)
    except Stop as e:
        line(False, "project.json", str(e))
        return 1
    has_base = run_git("rev-parse", "-q", "--verify", f"refs/heads/{p['base']}", cwd=main).returncode == 0
    line(has_base, f"base branch {p['base']}", "create it with a first commit")
    line(not git("status", "--porcelain", "--untracked-files=no", cwd=main), "clean tree", "commit or stash first")
    if extra := git("ls-files", "--others", "--exclude-standard", "--directory", cwd=main):
        line(False, "no untracked files", extra.splitlines()[0] + " (does not hold up a build)", hard=False)
    for level in ("quick", "affected", "full"):
        line(bool(p["gates"].get(level)), f"gate {level}", "missing in project.json",
             hard=level == "quick" and p["tier"] != "poc")
    if has_base:
        stalled = [x for x in lanes(main, p, features_at(main, p["base"])) if x.state == "stalled"]
        line(not stalled, "no stalled lanes",
             "; ".join(f"{x.id} ({x.why})" for x in stalled), hard=False)
    return 1 if bad else 0
