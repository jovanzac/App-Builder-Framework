"""fw validate and fw wave."""
import json
import re
import subprocess
import time
from itertools import combinations

from fw.core import (CARE, ID, KINDS, LANES, STATUSES, Stop, by_id, dial, features_at,
                     features_in_tree, group_number, history, lanes, load_plan, override,
                     record, setting_problems)

from fw import lens


# ---------- dependency graph ----------

def find_cycle(feats):
    state, stack = {}, []

    def visit(fid):
        state[fid] = 1
        stack.append(fid)
        for d in feats[fid].deps:
            if d not in feats:
                continue
            if state.get(d) == 1:
                return stack[stack.index(d):] + [d]
            if d not in state and (c := visit(d)):
                return c
        state[fid] = 2
        stack.pop()

    for fid in feats:
        if fid not in state and (c := visit(fid)):
            return c
    return None


def chain_lengths(feats):
    """Longest chain of unfinished features that starts at each feature."""
    users = {fid: [] for fid in feats}
    for f in feats.values():
        for d in f.deps:
            if d in users:
                users[d].append(f.id)
    memo = {}

    def length(fid):
        if fid not in memo:
            memo[fid] = 1 + max((length(u) for u in users[fid]), default=0)
        return memo[fid]

    return {fid: length(fid) for fid in feats}


def overlap(a, b):
    return sorted(set(a.touches) & set(b.touches))


def depends(feats, a, b):
    """a needs b, directly or not."""
    seen, todo = set(), list(feats[a].deps)
    while todo:
        d = todo.pop()
        if d == b:
            return True
        if d in feats and d not in seen:
            seen.add(d)
            todo += feats[d].deps
    return False


# ---------- evidence ----------

def missing_evidence(root, feature, ref=None):
    """Criteria of a feature with nothing to show for them."""
    missing = []
    prefix, num = feature.id.rsplit("-", 1)
    for n, kind in feature.criteria():
        if kind == "test":
            # AUTH-02 AC-3, auth_02_ac_3, auth02ac3 all count
            pattern = rf"{prefix}[-_ ]?{num}[-_ ]+AC[-_ ]?{n}([^0-9]|$)"
            args = ["git", "grep", "-qiE", "--untracked" if not ref else "-I", pattern]
            args += ([ref] if ref else []) + ["--", ".", ":!docs", ":!framework"]
            if subprocess.run(args, cwd=root, capture_output=True).returncode:
                missing.append(f"AC-{n} [test]")
        elif not re.search(rf"^\s*[-*]?\s*AC-{n}\s*:", evidence_section(feature), re.M):
            missing.append(f"AC-{n} [{kind}]")
    return missing


def evidence_section(feature):
    m = re.search(r"^## Evidence\s*\n(.*?)(?=^## |\Z)", feature.body, re.S | re.M)
    return m[1] if m else ""


# ---------- validate ----------

def check(root, p):
    """(errors, warnings, group ratings)"""
    errors, warnings, notes = setting_problems(p), [], []
    features = features_in_tree(root)
    groups, milestones, covered = load_plan(root)
    seen = {}
    for f in features:
        def err(msg):
            errors.append(f"{f.path}: {msg}")
        for problem in f.problems:
            err(problem)
        if not re.fullmatch(ID, f.id):
            err(f"id '{f.id}' should look like AUTH-02")
            continue
        if f.id in seen:
            err(f"duplicate id {f.id} (also {seen[f.id]})")
        seen[f.id] = f.path
        if not f.path.rsplit("/", 1)[1].startswith(f.id):
            err(f"file name should start with {f.id}")
        if f.module != f.path.split("/")[2]:
            err(f"module '{f.module}' does not match its folder")
        if not f.title:
            err("no title")
        if f.status not in STATUSES:
            err(f"unknown status '{f.status}'")
        if f.size not in ("S", "M", "L"):
            err(f"unknown size '{f.size}'")
        for c in f.care:
            if c not in CARE:
                err(f"unknown care mark '{c}'")
        if f.status != "dropped" and f.group not in groups:
            err(f"group '{f.group}' is not in docs/plan.md")
        criteria = f.criteria()
        if not criteria:
            err("no acceptance criteria")
        if len({n for n, _ in criteria}) != len(criteria):
            err("duplicate AC number")
        for n, kind in criteria:
            if kind not in KINDS:
                err(f"AC-{n}: unknown evidence kind [{kind}]")
        if not f.touches:
            warnings.append(f"{f.id}: no touches, so collisions cannot be seen")
        if len(f.body) > 6000:
            warnings.append(f"{f.id}: long file ({len(f.body) // 1000} KB)")

    feats = by_id(features)
    for f in feats.values():
        for d in f.deps:
            if d not in feats:
                errors.append(f"{f.id}: unknown dependency {d}")
            elif feats[d].status == "dropped" and f.status != "dropped":
                errors.append(f"{f.id}: depends on dropped {d}")
    for name, g in groups.items():
        if not g["milestone"]:
            errors.append(f"{name}: not under a milestone in docs/plan.md")
        if not g["exit"]:
            warnings.append(f"{name}: no exit")
        errors += [f"{name}: unknown group {a} in after" for a in g["after"] if a not in groups]
    for name, m in milestones.items():
        if not m["exit"]:
            warnings.append(f"{name}: no exit")

    brief = root / "docs/brief.md"
    wanted = set(re.findall(r"^- (SC-\d+)\b", brief.read_text(encoding="utf-8"), re.M)) if brief.exists() and p["tier"] != "poc" else set()
    for f in feats.values():
        if f.status != "dropped":
            covered |= set(f.covers)
    errors += [f"brief: {sc} is not covered by a feature or later milestone"
               for sc in sorted(wanted - covered)]

    if cycle := find_cycle(feats):
        errors.append("circular dependency: " + " -> ".join(cycle))
        return errors, warnings, notes
    for f in feats.values():
        if f.status == "done" and dial(p, "tests", f.module) != "poc" and (gone := missing_evidence(root, f)):
            for g in gone:
                (warnings if "judge" in g else errors).append(f"{f.id}: done without evidence for {g}")
    return errors, warnings, rate_groups(feats, groups)


def rate_groups(feats, groups):
    notes = []
    for name in sorted(groups, key=group_number):
        mine = {f.id: f for f in feats.values()
                if f.group == name and f.status in ("planned", "in-progress")}
        if not mine:
            continue
        start = [f for f in mine.values() if not set(f.deps) & set(mine)]
        longest = max(chain_lengths(mine).values())
        clashes = [(a.id, b.id, o) for a, b in combinations(mine.values(), 2)
                   if (o := overlap(a, b)) and not depends(feats, a.id, b.id)
                   and not depends(feats, b.id, a.id)]
        together = len(pick(start, [], len(start)))
        text = f"{name}: {len(mine)} features, {together} can start together, longest chain {longest}"
        if clashes:
            text += "; collide: " + ", ".join(f"{a}/{b} on {'+'.join(o)}" for a, b, o in clashes[:3])
        if len(mine) > 2 and together == 1:
            text += "  SLOW: " + ("same places touched" if len(start) > 1 else "one long chain")
        notes.append(text)
    return notes


def cmd_validate(root, p, args):
    errors, warnings, notes = check(root, p)
    for e in errors:
        print("ERROR", e)
    for w in warnings:
        print("note ", w)
    for n in notes:
        print("group", n)
    print(f"{len(errors)} errors, {len(warnings)} notes")
    return 1 if errors else 0


# ---------- wave ----------

def pick(candidates, busy, limit, allow_overlap=False):
    """Greedy: in order, skip anything that touches what is already taken."""
    taken = list(busy)
    chosen = []
    for f in candidates:
        if len(chosen) >= limit:
            break
        if not allow_overlap and any(overlap(f, t) for t in taken):
            continue
        chosen.append(f)
        taken.append(f)
    return chosen


def suggested_lanes(p, past):
    start = p["lanes"].get("start") or LANES[p["tier"]]
    last = [h["result"] for h in past if h["result"] not in ("wave", "lane-gate", "review")][-5:]
    if "conflict" in last:
        return max(1, start - 1), "a recent merge clashed"
    if len(last) == 5 and set(last) == {"merged"}:
        return start + 1, "recent merges were clean"
    return start, ""


def model_for(p, f, past, milestone):
    failures = sum(h.get("id") == f.id and h["result"] in ("gate", "lane-gate") for h in past)
    serious = any(h.get("id") == f.id and h["result"] == "review" for h in past)
    escalate = p["models"].get("escalate", True) and (failures >= 2 or serious)
    hard = f.care or f.size == "L" or milestone == "M0" or escalate
    return p["models"].get("care" if hard else "routine", "opus" if hard else "sonnet")


def guide_paths(root, p, f):
    guides, langs, _ = lens.for_feature(root, p, f)
    return [f"framework/guides/{g}.md" for g in guides] + [f"framework/guides/lang/{x}.md" for x in langs
                                                          if lens.exists(f"lang/{x}.md")]


def needs_review(p, f):
    """Whether the lane calls the reviewer itself."""
    return bool(f.care) or dial(p, "review", f.module) in ("standard", "production")


def share_lane(lead, feats, taken, names):
    """Small features that would have to wait for this one anyway ride in its lane."""
    if lead.size != "S" or lead.care:
        return []
    lane, done = [lead], {i for i, f in feats.items() if f.status == "done"}
    for f in sorted(feats.values(), key=lambda f: (group_number(f.group), f.id)):
        if len(lane) == 3:
            break
        if (f.id in taken or f is lead or f.size != "S" or f.care or f.status != "planned"
                or f.module != lead.module
                or names and f.id not in names and f.group not in names):
            continue
        ids = {x.id for x in lane}
        waits = set(f.deps) & ids or any(overlap(f, x) for x in lane)
        if waits and set(f.deps) <= done | ids and set(f.touches) <= {t for x in lane for t in x.touches}:
            lane.append(f)
    return lane[1:]


def plan_wave(root, p, names=(), limit=None, allow_overlap=False, track=None):
    features = features_at(root, p["base"])
    feats = by_id(features)
    if cycle := find_cycle(feats):
        raise Stop("circular dependency: " + " -> ".join(cycle))
    groups, _, _ = load_plan(root)
    for n in names:
        if n not in feats and n not in groups:
            raise Stop(f"unknown group or feature: {n}")
    current = lanes(root, p, features)
    in_flight = {lane.id for lane in current} | {f.id for lane in current for f in lane.features}
    ready = [f for f in feats.values()
             if f.status in ("planned", "in-progress") and f.id not in in_flight
             and all(d in feats and feats[d].status == "done" for d in f.deps)
             and (not names or f.id in names or f.group in names)
             and (not track or f.meta.get("track") == track)]
    todo = {f.id: f for f in feats.values() if f.status in ("planned", "in-progress")}
    chain = chain_lengths(todo)
    ready.sort(key=lambda f: (-chain[f.id], group_number(f.group), f.id))
    past = history(root)
    suggested, why = suggested_lanes(p, past)
    # finished lanes still hold their places until merged; only open ones use a slot
    busy = [feats[i] for i in in_flight if i in feats]
    busy += [f for lane in current for f in lane.features if f.id not in feats]
    slots = max(0, (limit or suggested) - sum(lane.state != "finished" for lane in current))
    free = pick(ready, busy, len(ready))
    chosen = pick(ready, busy, slots, allow_overlap)
    taken, riders = in_flight | {f.id for f in chosen}, {}
    for f in chosen:
        riders[f.id] = share_lane(f, feats, taken, names)
        taken |= {x.id for x in riders[f.id]}
    return {
        "lanes": current, "chosen": chosen, "riders": riders, "ready": ready, "could_run": len(free),
        "suggested": suggested, "why": why, "chain": chain,
        "model": {f.id: model_for(p, f, past, groups.get(f.group, {}).get("milestone"))
                  for f in list(feats.values())},
        "left": len(todo),
    }


def branch_for(f):
    slug = re.sub(r"[^a-z0-9]+", "-", f.title.lower()).strip("-")[:40].rstrip("-")
    return f"feat/{f.id}-{slug}" if slug else f"feat/{f.id}"


def cmd_wave(root, p, args):
    w = plan_wave(root, p, args.names, args.lanes, args.allow_overlap, args.track)
    if args.allow_overlap:
        override(root, "lanes do not overlap", " ".join(f.id for f in w["chosen"]))
    if args.lanes and args.lanes > w["suggested"]:
        override(root, "suggested lane count", f"{args.lanes} instead of {w['suggested']}")
    extra = [t for t in p["lanes"].get("tools", []) if t not in ("docs", "browser")]
    if args.json:
        ids = [i.id for f in w["chosen"] for i in [f, *w["riders"][f.id]]]
        waves = [h["ids"] for h in history(root) if h["result"] == "wave"]
        # asked again before anything started: still the same wave
        if ids and (not waves or waves[-1] != ids):
            record(root, result="wave", ids=ids, at=int(time.time()))
        print(json.dumps({
            "stalled": [{"id": x.id, "branch": x.branch, "why": x.why,
                        "worktree": str(x.worktree) if x.worktree else None,
                        "model": w["model"].get(x.id)}
                       for x in w["lanes"] if x.state == "stalled"],
            "running": [x.id for x in w["lanes"] if x.state == "running"],
            "finished": [x.id for x in w["lanes"] if x.state == "finished"],
            "start": [{"id": f.id, "title": f.title, "file": f.path, "branch": branch_for(f),
                       "model": w["model"][f.id], "care": f.care, "size": f.size,
                       "review": needs_review(p, f), "reviewers": 2 if "critical" in f.care else 1,
                       "guides": guide_paths(root, p, f),
                       "with": [{"id": x.id, "file": x.path} for x in w["riders"][f.id]]}
                      for f in w["chosen"]],
            "runner": p["lanes"].get("runner", "agents"),
            # tools the builder agent does not have mean a general agent with its instructions
            "agent": "general-purpose" if extra else "builder", "extraTools": extra,
            "couldRun": w["could_run"], "suggested": w["suggested"]}, indent=1))
        return 0
    for x in w["lanes"]:
        label = {"stalled": "STALLED ", "running": "running ", "finished": "to merge"}[x.state]
        print(f"{label} {x.id}  {x.branch}  {x.why}  model {w['model'].get(x.id, '-')}".rstrip())
    for f in w["chosen"]:
        care = f" care {'+'.join(f.care)}" if f.care else ""
        print(f"start    {f.id}  {f.title}  [{f.group} {f.size}{care}] model {w['model'][f.id]}  chain {w['chain'][f.id]}"
              + (f"  with {', '.join(x.id for x in w['riders'][f.id])}" if w["riders"][f.id] else ""))
    note = f" ({w['why']})" if w["why"] else ""
    print(f"{len(w['ready'])} ready, {w['could_run']} could run without colliding, "
          f"suggested lanes {w['suggested']}{note}, {w['left']} features left")
    if not w["chosen"] and not w["lanes"]:
        print("nothing can start" if w["left"] else "everything is done" if w["model"] else "no features yet")
    return 0
