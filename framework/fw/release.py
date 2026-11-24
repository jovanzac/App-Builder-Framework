"""fw deploy, fw scale and fw upgrade."""
import os
import re
import subprocess
import time

from fw.building import run_gate
from fw.core import (LANES, TIERS, Stop, git, log_decision, main_checkout, run_git, save_project)
from fw.setup import KIT, write_scope

LOG = "docs/deploy-log.md"


# ---------- deploy ----------

def step(root, command, name, commit):
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "FW_COMMIT": commit}
    r = subprocess.run(command, shell=True, cwd=root, env=env, stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    log = root / f".fw/logs/deploy-{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(out, encoding="utf-8", newline="\n")
    print(f"  {'FAIL' if r.returncode else 'pass'} {name}")
    if r.returncode:
        for line in [x for x in out.splitlines() if x.strip()][-6:]:
            print("      " + line[:160])
        print(f"      log: {log}")
    return r.returncode == 0


def note(root, what, commit, result):
    f = root / LOG
    f.parent.mkdir(parents=True, exist_ok=True)
    old = f.read_text(encoding="utf-8") if f.exists() else "# Deploys\n"
    f.write_text(old.rstrip("\n") + f"\n- {time.strftime('%Y-%m-%d %H:%M')} · {what} · {commit} · {result}\n",
                 encoding="utf-8", newline="\n")
    git("add", LOG, cwd=root)
    git("commit", "-q", "-m", f"docs: deploy log, {result}", cwd=root)


def cmd_deploy(root, p, args):
    if main_checkout(root) != root:
        raise Stop("deploy from the main checkout")
    d = p.get("deploy", {})
    command = d.get("rollback" if args.rollback else "run")
    if not command or not d.get("smoke"):
        raise Stop("project.json has no deploy commands (run, smoke, rollback): /app-ship sets them up")
    if not args.approved:
        raise Stop("needs the user's go-ahead for this deploy (then pass --approved)")
    if git("branch", "--show-current", cwd=root) != p["base"]:
        raise Stop(f"be on {p['base']}")
    if dirt := git("status", "--porcelain", cwd=root):
        raise Stop(f"uncommitted changes: {dirt.splitlines()[0]}")
    commit = git("rev-parse", "--short", "HEAD", cwd=root)
    what = "rollback" if args.rollback else "deploy"
    # a rollback must work when the code here is broken, so it does not wait for gates
    if not args.rollback and (gate := run_gate(root, p, "full")) != "passed":
        raise Stop(f"full gate {gate}: nothing deployed", 1)
    # what a rollback brings back is known to its command, not to this commit
    mark = f"back from what was live (code at {commit})" if args.rollback else commit
    print(f"{what} {mark}")
    if not step(root, command, what, commit):
        note(root, what, mark, f"{what} command failed")
        print(f"{what} command failed: check what is live")
        return 1
    if not step(root, d["smoke"], "smoke", commit):
        note(root, what, mark, "smoke test failed")
        print("SMOKE TEST FAILED. " + ("The rollback did not restore a working state." if args.rollback
                                       else "Offer a rollback: fw deploy --rollback"))
        return 5
    note(root, what, mark, "live")
    print(f"live; logged and committed in {LOG}")
    return 0


# ---------- scale ----------

def profile_part(tier, title):
    t = (KIT / "profiles" / f"{tier}.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {title}\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    return [x[2:].strip() for x in m[1].splitlines() if x.startswith("- ")]


def cmd_scale(root, p, args):
    old, new = p["tier"], args.tier
    if new not in TIERS:
        raise Stop(f"tier must be one of {', '.join(TIERS)}")
    if new == old:
        raise Stop(f"already {old}")
    if not args.apply:
        print(f"{old} -> {new}")
        before = profile_part(old, "Always")
        for x in profile_part(new, "Always"):
            if x not in before:
                print(f"+ {x}")
        after = profile_part(new, "Always")
        for x in before:
            if x not in after:
                print(f"- {x}")
        if old == "poc":
            for t in p.get("traits", []):
                f = KIT / "traits" / f"{t}.md"
                for line in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
                    if line.startswith("- "):
                        print(f"+ {t}: {line[2:]}")
        print("Turn these into features, then: fw scale " + new + " --apply")
        return 0
    p["tier"] = new
    if p["lanes"].get("start") == LANES[old]:
        p["lanes"]["start"] = LANES[new]
    save_project(root, p)
    write_scope(root, p)
    log_decision(root, "Scale changed", f"{old} to {new}, approved by the user")
    print(f"{old} -> {new}: project.json, scope rule and decision log updated")
    return 0


# ---------- upgrade ----------

OWNED = re.compile(r"framework/|\.claude/(skills/app-[^/]+|agents|hooks)/|\.githooks/|(fw|fw\.cmd|GUIDE\.md)$")


def blobs(root, ref):
    out = {}
    for line in git("ls-tree", "-r", "--full-tree", "-z", ref, cwd=root).split("\0"):
        if line:
            meta, path = line.split("\t", 1)
            if OWNED.match(path):
                out[path] = meta.split()[2]
    return out


def cmd_upgrade(root, p, args):
    if "framework" not in git("remote", cwd=root).split():
        raise Stop("no remote called framework: add the framework's address as one")
    if run_git("rev-parse", "-q", "--verify", "refs/heads/framework", cwd=root).returncode:
        raise Stop("no branch called framework to compare with (fw init --fresh makes it)")
    if args.apply and (dirt := git("status", "--porcelain", cwd=root)):
        raise Stop(f"uncommitted changes: {dirt.splitlines()[0]}")
    git("fetch", "-q", "framework", args.branch, cwd=root)
    new_ref = git("rev-parse", "FETCH_HEAD", cwd=root)
    was, new, here = blobs(root, "refs/heads/framework"), blobs(root, new_ref), blobs(root, "HEAD")
    changed = take = 0
    for path in sorted(set(was) | set(new)):
        w, n, h = was.get(path), new.get(path), here.get(path)
        if n == h or n == w:
            continue
        changed += 1
        if n is None:
            print(f"gone upstream {path} (left here)")
        elif h == w or h is None and w is None:
            take += 1
            print(f"{'update' if h else 'add   '} {path}")
            if args.apply:
                git("checkout", new_ref, "--", path, cwd=root)
        else:
            print(f"KEPT   {path} (changed or removed by you; theirs: git show {new_ref[:9]}:{path})")
    if not changed:
        print("up to date")
        return 0
    if args.apply:
        git("branch", "-f", "framework", new_ref, cwd=root)
        print(f"{take} files taken and staged: look them over, run the gates, then commit")
    else:
        print(f"see changes: git diff framework {new_ref[:9]} -- framework .claude GUIDE.md; take them: fw upgrade --apply")
    return 0
