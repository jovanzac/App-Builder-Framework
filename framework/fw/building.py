"""fw gate and fw merge."""
import json
import os
import re
import subprocess
import time
from pathlib import Path

from fw.core import (ID, Stop, by_id, dial, features_at, git, glob_regex, lanes,
                     load_project, log_decision, main_checkout, override, record, run_git,
                     touched_modules, with_dependents, worktrees)
from fw.hooks import tracked_secrets
from fw.lens import watch
from fw.planning import missing_evidence

BUDGET = {"quick": 120, "affected": 480, "full": 1200}
FAIL_LINE = re.compile(r"^\s*(FAIL|FAILED|ERROR|not ok|✗|×|E  )|\berror\b.*:|: error", re.I)


# ---------- gate ----------

def changed_files(root, base):
    r = run_git("merge-base", base, "HEAD", cwd=root)
    start = r.stdout.strip() if r.returncode == 0 else "HEAD"
    files = git("diff", "--name-only", start, cwd=root).splitlines()
    files += git("ls-files", "--others", "--exclude-standard", cwd=root).splitlines()
    return sorted(set(files))


def run_gate(root, p, level, files=None, logs=None):
    """passed, failed or missing. Prints a few lines; full output goes to the logs."""
    steps = p["gates"].get(level) or []
    if not steps:
        print(f"gate {level}: MISSING (nothing set in project.json, so nothing was checked)")
        return "missing"
    logs = Path(logs or root / ".fw/logs")
    logs.mkdir(parents=True, exist_ok=True)
    if files is None:
        files = changed_files(root, p["base"])
    modules = touched_modules(p, files)
    if level == "affected":
        modules = with_dependents(p, modules)
    names = " ".join(sorted(modules))
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "FW_MODULES": names}
    began, failed, ran = time.time(), 0, 0
    if level == "full":
        found = tracked_secrets(root)
        print(f"  {'FAIL' if found else 'pass'} secrets scan")
        for x in found[:8]:
            print("      " + x)
        failed, ran = int(bool(found)), 1
    for i, step in enumerate(steps, 1):
        cmd = step if isinstance(step, str) else step["run"]
        name = cmd if isinstance(step, str) else step.get("name", cmd)
        if "{modules}" in cmd:
            if not modules:
                print(f"  skip {name} (no module touched)")
                continue
            cmd = cmd.replace("{modules}", names)
        t = time.time()
        r = subprocess.run(cmd, shell=True, cwd=root, env=env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
        log = logs / f"{level}-{i}.log"
        log.write_text(out, encoding="utf-8", newline="\n")
        ran += 1
        print(f"  {'FAIL' if r.returncode else 'pass'} {name}  {time.time() - t:.0f}s")
        if r.returncode:
            failed += 1
            lines = [x.rstrip() for x in out.splitlines() if x.strip()]
            for x in ([x for x in lines if FAIL_LINE.search(x)] or lines[-8:])[:8]:
                print("      " + x[:160])
            print(f"      log: {log}")
    spent = time.time() - began
    if spent > BUDGET[level]:
        print(f"  note: took {spent:.0f}s, budget {BUDGET[level]}s")
    result = "failed" if failed else "passed" if ran else "skipped"
    print(f"gate {level}: {result}")
    note_gate(root, level, result)
    return result


def cmd_gate(root, p, args):
    result = run_gate(root, p, args.level)
    lane = re.match(rf"feat/({ID})", git("branch", "--show-current", cwd=root))
    if lane and result == "failed":
        record(root, id=lane[1], result="lane-gate", gate=args.level, at=int(time.time()))
    return {"passed": 0, "skipped": 0, "failed": 1, "missing": 3}[result]


def note_gate(root, level, result):
    """Remember the last result on the main checkout, for the progress page."""
    if main_checkout(root) != root:
        return
    f = root / ".fw/gates.json"
    old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    old[level] = {"result": result, "at": time.strftime("%Y-%m-%d %H:%M")}
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(old), encoding="utf-8")


# ---------- merge ----------

class Refused(Exception):
    def __init__(self, result, message):
        super().__init__(message)
        self.result = result


def touched_by(root, start, end):
    return set(git("diff", "--name-only", "--no-renames", start, end, cwd=root).splitlines())


def sync(tree, p, base):
    """Merge base into the lane and settle the known hotspots."""
    start = git("merge-base", "HEAD", base, cwd=tree)
    ours, theirs = touched_by(tree, start, "HEAD"), touched_by(tree, start, base)
    r = run_git("merge", "--no-commit", "--no-ff", base, cwd=tree)
    conflicts = set(git("diff", "--name-only", "--diff-filter=U", cwd=tree).splitlines())
    if r.returncode and not conflicts:
        run_git("merge", "--abort", cwd=tree)
        raise Refused("conflict", f"git could not merge: {(r.stderr or r.stdout).strip()[:300]}")
    try:
        rebuild = []
        for spot in p["hotspots"]:
            rx = glob_regex(spot["glob"])
            if not (any(rx.match(f) for f in ours) and any(rx.match(f) for f in theirs)):
                continue
            if spot.get("run"):
                rebuild.append(spot["run"])
                for f in sorted(c for c in conflicts if rx.match(c)):
                    if spot["do"] not in ("regenerate", "relock"):
                        continue
                    # start from base's copy, then rebuild it from the merged sources
                    if run_git("checkout", "--theirs", "--", f, cwd=tree).returncode:
                        git("rm", "-q", "--", f, cwd=tree)
                    else:
                        git("add", "--", f, cwd=tree)
                    conflicts.discard(f)
        # only once every source is settled
        for command in [] if conflicts else dict.fromkeys(rebuild):
            s = subprocess.run(command, shell=True, cwd=tree, capture_output=True,
                               stdin=subprocess.DEVNULL)
            if s.returncode:
                tail = (s.stderr or s.stdout).decode("utf-8", "replace").strip()[-200:]
                raise Refused("conflict", f"hotspot command failed ({command}): {tail}")
            git("add", "-A", cwd=tree)
        if conflicts:
            raise Refused("conflict", "needs a decision: " + ", ".join(sorted(conflicts)))
        if run_git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=tree).returncode == 0:
            git("commit", "-q", "-m", f"merge: {base} into lane", cwd=tree)
    except (Refused, Stop):
        run_git("merge", "--abort", cwd=tree)
        raise


def lane_tree(root, lane):
    """The lane's worktree, or a fresh one if it has none."""
    if lane.worktree and lane.worktree.exists():
        return lane.worktree
    tree = root / ".fw/worktrees" / lane.id
    git("worktree", "add", "-q", str(tree), lane.branch, cwd=root)
    return tree


def merge_lane(root, p, lane, waive, accept=None):
    title = by_id(lane.features).get(lane.id)
    unfinished = [f.id for f in lane.features if f.status == "in-progress"]
    if unfinished:
        raise Refused("unfinished", "still in progress: " + ", ".join(unfinished))
    if lane.state != "finished":
        raise Refused("unfinished", f"lane is {lane.state}: {lane.why}")
    for f in lane.features:
        if dial(p, "tests", f.module) != "poc":
            if f.status == "done" and (gone := missing_evidence(root, f, lane.branch)) and not waive:
                # a verdict is given at the milestone, so a lane never waits for one
                hard = [g for g in gone if "judge" not in g]
                if not hard:
                    print(f"  note: {f.id} says nothing about {', '.join(gone)}; look at it at the milestone")
                    continue
                gone = hard
                raise Refused("evidence", f"{f.id} has no evidence for {', '.join(gone)}")
    tree = lane_tree(root, lane)
    logs = root / ".fw/logs" / lane.id
    base = p["base"]
    sync(tree, p, base)
    files = sorted(touched_by(tree, base, "HEAD"))
    hard, soft = watch(tree, base)
    for x in soft[:8]:
        print(f"  look: {x}")
    if hard and not accept:
        raise Refused("watch", "checks may be weaker: " + "; ".join(hard[:4]))
    merged_p = load_project(tree)
    quick = run_gate(tree, merged_p, "quick", files, logs)
    if quick == "missing" and not waive:
        raise Refused("gate", "no quick gate, so nothing proves this lane works")
    if quick == "failed" or run_gate(tree, merged_p, "affected", files, logs) == "failed":
        raise Refused("gate", "gate failed")
    if dirt := git("status", "--porcelain", "--untracked-files=no", cwd=tree):
        raise Refused("gate", f"gates left changes behind: {dirt.splitlines()[0]}")
    name = f"{lane.id} {title.title if title else ''}".strip()
    if p["lanes"].get("merge", "local") == "pr":
        open_pr(root, p, lane, name)
        return files
    r = run_git("merge", "--no-ff", "-q", "-m", f"merge: {name}", lane.branch, cwd=root)
    if r.returncode:
        run_git("merge", "--abort", cwd=root)
        raise Refused("conflict", f"merge into {base} failed: {(r.stderr or r.stdout).strip()[:200]}")
    if waive:
        override(root, "evidence and gates before merge", lane.id)
        log_decision(root, f"{lane.id} · merged with a lowered floor", waive)
        git("add", "docs/decisions.md", cwd=root)
        git("commit", "-q", "-m", f"docs: waiver for {lane.id}", cwd=root)
    if accept and hard:
        override(root, "weaker checks need a reason", lane.id)
        log_decision(root, f"{lane.id} · watch list accepted", f"{accept} ({'; '.join(hard[:4])})")
        git("add", "docs/decisions.md", cwd=root)
        git("commit", "-q", "-m", f"docs: watch list accepted for {lane.id}", cwd=root)
    clean_up(root, lane, tree)
    return files


def open_pr(root, p, lane, name):
    """Push the lane's branch and open a pull request. Only after the user's yes."""
    body = "\n".join([f"Feature {lane.id}", "", *(f"- {f.id}: {f.title}" for f in lane.features if f.status == "done"),
                      "", "Quick gate passed locally; see the affected gate in CI."])
    if run_git("push", "-q", "-u", "origin", lane.branch, cwd=root).returncode:
        raise Refused("push", "could not push the branch")
    gh = os.environ.get("FW_GH", "gh")
    r = subprocess.run([*gh.split("|"), "pr", "create", "--base", p["base"], "--head", lane.branch,
                        "--title", f"feat: {name}", "--body", body],
                       cwd=root, capture_output=True, encoding="utf-8", errors="replace")
    if r.returncode and "already exists" not in r.stderr:
        raise Refused("push", f"branch pushed, pull request not opened: {r.stderr.strip()[:200]}")
    print(f"  pull request: {r.stdout.strip() or 'updated'}")


def clear_merged(root, p):
    """Pull requests merged elsewhere: remove lanes whose branch is already in base."""
    done = {f.id for f in features_at(root, p["base"]) if f.status == "done"}
    for branch, tree in worktrees(root).items():
        m = re.match(rf"feat/({ID})", branch)
        if m and m[1] in done and run_git("merge-base", "--is-ancestor", branch, p["base"], cwd=root).returncode == 0:
            if run_git("worktree", "remove", str(tree), cwd=root).returncode == 0:
                run_git("branch", "-d", branch, cwd=root)
                print(f"{m[1]}: merged, lane removed")


def cmd_note(root, p, args):
    """A reviewer found a serious design problem: the lane moves up a model."""
    record(root, id=args.id, result="review", why=args.why or "", at=int(time.time()))
    print(f"{args.id}: noted, fw wave moves it up a model")
    return 0


def clean_up(root, lane, tree):
    """Remove the merged worktree and branch. Never forced, so nothing unmerged is lost."""
    r = run_git("worktree", "remove", str(tree), cwd=root)
    if r.returncode:
        print(f"  note: worktree kept: {r.stderr.strip()[:160]}")
        return
    own = f"worktree-{tree.name}"       # the branch the harness made for an agent
    for b in (lane.branch, own):
        if run_git("rev-parse", "-q", "--verify", f"refs/heads/{b}", cwd=root).returncode == 0:
            r = run_git("branch", "-d", b, cwd=root)
            if r.returncode:
                print(f"  note: branch {b} kept: {r.stderr.strip().splitlines()[0][:120]}")


def cmd_merge(root, p, args):
    root = main_checkout(root)
    p = load_project(root)
    pr = p["lanes"].get("merge", "local") == "pr"
    if git("branch", "--show-current", cwd=root) != p["base"]:
        raise Stop(f"the main checkout must be on {p['base']}")
    # untracked leftovers are harmless: git refuses by itself if a merge would overwrite one
    if dirt := git("status", "--porcelain", "--untracked-files=no", cwd=root):
        raise Stop(f"the main checkout has uncommitted changes: {dirt.splitlines()[0]}")
    if pr:
        clear_merged(root, p)
        if not args.approved:
            raise Stop("pull-request mode pushes the lane's branch: needs the user's OK (then pass --approved)")
        if args.waive:
            raise Stop("a waiver belongs in the pull request, not here")
    if p["tier"] == "production" and not args.approved:
        raise Stop("production: merging needs the user's OK (then pass --approved)")
    for n in args.ids:
        if not re.fullmatch(ID, n):
            raise Stop(f"not a feature id: {n}")
    if (args.waive or args.accept) and len(args.ids) != 1:
        raise Stop("--waive and --accept work on exactly one named feature")
    found = lanes(root, p, features_at(root, p["base"]))
    if args.ids:
        chosen = [x for x in found if x.id in args.ids]
        if absent := set(args.ids) - {x.id for x in chosen}:
            raise Stop("no open lane for " + ", ".join(sorted(absent)))
    else:
        chosen = [x for x in found if x.state == "finished"]
    if not chosen:
        print("no finished lanes to merge")
        return 0
    start = git("rev-parse", "HEAD", cwd=root)
    bad = merged = 0
    for lane in chosen:
        print(f"{lane.id} ({lane.branch})")
        try:
            merge_lane(root, p, lane, args.waive, args.accept)
        except Refused as e:
            bad += 1
            record(root, id=lane.id, result=e.result, at=int(time.time()))
            print(f"  NOT MERGED ({e.result}): {e}")
            continue
        merged += 1
        record(root, id=lane.id, result="pr" if pr else "merged", at=int(time.time()))
        print("  pull request open" if pr else "  merged")
    print(f"{merged} {'sent as pull requests' if pr else 'merged'}, {bad} not {'sent' if pr else 'merged'}")
    if merged and not pr:
        p = load_project(root)
        files = sorted(touched_by(root, start, "HEAD"))
        print(f"on {p['base']}:")
        if run_gate(root, p, "affected", files) == "failed":
            print(f"{p['base']} IS RED: fix it before starting new lanes")
            return 4
    return 3 if bad else 0


# ---------- resume ----------

def cmd_resume(root, p, args):
    """Save a stopped lane's unfinished work and free its branch for a new builder."""
    root = main_checkout(root)
    lane = next((x for x in lanes(root, p, features_at(root, p["base"])) if x.id == args.id), None)
    if not lane:
        raise Stop(f"no open lane for {args.id}")
    if lane.state == "finished" and not args.back:
        raise Stop(f"{args.id} is finished: merge it, or send it back to a builder with --back")
    tree = lane.worktree
    if tree and tree.exists() and tree != root:
        if git("status", "--porcelain", cwd=tree):
            git("add", "-A", cwd=tree)
            r = run_git("commit", "-q", "-m", "chore: save unfinished work", cwd=tree)
            if r.returncode:
                raise Stop(f"could not save its work, nothing removed: {(r.stdout + r.stderr).strip()[:200]}", 1)
        run_git("worktree", "unlock", str(tree), cwd=root)
        r = run_git("worktree", "remove", str(tree), cwd=root)
        if r.returncode:
            # Windows: a process still has the folder open. Free the branch, leave the folder.
            # only inside a real worktree: without its .git file, git would act on the main checkout
            if (tree / ".git").is_file() and lane.branch in worktrees(root):
                git("checkout", "-q", "--detach", cwd=tree)
            print(f"note: folder kept, something has it open: {tree}")
        run_git("branch", "-d", f"worktree-{tree.name}", cwd=root)
    run_git("worktree", "prune", cwd=root)
    print(f"resume {lane.id} on {lane.branch}")
    print(git("log", "--oneline", f"{p['base']}..{lane.branch}", cwd=root) or "no commits yet")
    return 0
