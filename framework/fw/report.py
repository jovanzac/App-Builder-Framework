"""fw progress, fw cost and fw guide. No model, no tokens."""
import json
import re
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from fw.core import (ID, Stop, by_id, features_at, group_number, history, lanes,
                     load_plan, load_project, main_checkout, merges, overrides, run_git,
                     save_project)
from fw.planning import find_cycle, missing_evidence, plan_wave

KIT = Path(__file__).resolve().parent.parent


# ---------- progress ----------

def section(text, title):
    m = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m[1] if m else ""


def todos(root):
    f = root / "docs/deploy.md"
    if not f.exists():
        return []
    rows = []
    for line in section(f.read_text(encoding="utf-8"), "Your to-dos").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.strip().startswith("|") and len(cells) >= 2 and not set(cells[0]) <= set("-: ") \
                and cells[0].lower() not in ("to do", "to-do", "todo"):
            rows.append({"what": cells[0], "by": cells[-1]})
    return rows


def open_questions(features):
    out = []
    for f in features:
        if f.status in ("done", "dropped"):
            continue
        for line in section(f.body, "Questions").splitlines():
            line = line.strip().lstrip("-* ").strip()
            if line and not line.lower().startswith(("resolved", "none")):
                out.append({"id": f.id, "text": line})
    return out


def gather(root):
    root = main_checkout(root)
    p = load_project(root)
    has_base = run_git("rev-parse", "-q", "--verify", f"refs/heads/{p['base']}", cwd=root).returncode == 0
    features = features_at(root, p["base"]) if has_base else []
    groups, milestones, _ = load_plan(root)
    wave = plan_wave(root, p) if features and not find_cycle(by_id(features)) else None
    live = lanes(root, p, features) if has_base else []
    running = {x.id for x in live}
    ready = {f.id for f in wave["ready"]} if wave else set()

    def state(f):
        if f.status in ("done", "dropped"):
            return f.status
        return "running" if f.id in running else "ready" if f.id in ready else "waiting"

    feats = [{"id": f.id, "title": f.title, "group": f.group, "size": f.size, "care": f.care,
              "deps": f.deps, "state": state(f),
              "judge": [n for n, k in f.criteria() if k == "judge"]}
             for f in sorted(features, key=lambda f: (group_number(f.group), f.id))]
    gates_file = root / ".fw/gates.json"
    return {
        "name": p.get("name", root.name), "tier": p["tier"], "at": time.strftime("%Y-%m-%d %H:%M"),
        "stage": p["stage"],
        "milestones": [{"id": m, "exit": v["exit"],
                        "groups": [{"id": g, "after": d["after"], "exit": d["exit"],
                                    "features": [x for x in feats if x["group"] == g]}
                                   for g, d in groups.items() if d["milestone"] == m]}
                       for m, v in milestones.items()],
        "counts": Counter(x["state"] for x in feats), "total": len(feats),
        "lanes": [{"id": x.id, "branch": x.branch, "state": x.state, "why": x.why,
                   "covered": covered(root, x)} for x in live],
        "next": [{"id": f.id, "title": f.title, "model": wave["model"][f.id]} for f in wave["chosen"]] if wave else [],
        "todos": todos(root), "questions": open_questions(features),
        "verdicts": [{"id": x["id"], "criteria": x["judge"]} for x in feats
                     if x["judge"] and x["state"] == "done"],
        "gates": json.loads(gates_file.read_text(encoding="utf-8")) if gates_file.exists() else {},
        "merges": Counter(h["result"] for h in merges(root)),
        "waves": wave_costs(root),
    }


def covered(root, lane):
    """Criteria with evidence on the lane's branch, as it stands."""
    f = by_id(features_at(root, lane.branch)).get(lane.id)
    if not f:
        return ""
    total = len(f.criteria())
    return f"{total - len(missing_evidence(root, f, lane.branch))}/{total} criteria"


def page(data, live=False):
    html = (KIT / "progress.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return html.replace("/*LIVE*/false", "true" if live else "false").replace("/*DATA*/null", blob)


def text(d):
    c = d["counts"]
    out = [f"{d['name']} ({d['tier']})  {c.get('done', 0)} of {d['total']} done, {c.get('running', 0)} running, "
           f"{c.get('ready', 0)} ready, {c.get('waiting', 0)} waiting"]
    out.append("stage: " + ", ".join(f"{k} {v}" for k, v in sorted(d["stage"].items())))
    for m in d["milestones"]:
        for g in m["groups"]:
            done = sum(f["state"] == "done" for f in g["features"])
            out.append(f"  {m['id']} {g['id']}: {done}/{len(g['features'])} done")
    out += [f"lane {x['id']}: {x['state']} {x['covered']} {x['why']}".rstrip() for x in d["lanes"]]
    out += [f"wave {i}: {', '.join(x['ids'])}  {x['in'] // 1000}k input" for i, x in enumerate(d["waves"], 1)]
    out += [f"gate {k}: {v['result']} at {v['at']}" for k, v in d["gates"].items()]
    out += [f"question {q['id']}: {q['text'][:100]}" for q in d["questions"]]
    out += [f"verdict wanted: {v['id']} AC-{', AC-'.join(map(str, v['criteria']))}" for v in d["verdicts"]]
    out += [f"to do by {t['by']}: {t['what'][:100]}" for t in d["todos"]]
    return "\n".join(out)


def serve(root, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            # only answer to local names, so another site cannot read it through DNS tricks
            if (self.headers.get("Host") or "").split(":")[0] not in ("127.0.0.1", "localhost"):
                return self.send_error(403)
            try:
                if self.path == "/data":
                    body, kind = json.dumps(gather(root)), "application/json"
                elif self.path == "/":
                    body, kind = page(gather(root), True), "text/html"
                else:
                    return self.send_error(404)
            except (Stop, OSError, ValueError) as e:
                return self.send_error(503, str(e)[:80].replace("\n", " "))
            raw = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"http://127.0.0.1:{server.server_port}  (Ctrl+C stops it)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def cmd_progress(root, p, args):
    if args.url:
        p["progressUrl"] = args.url
        save_project(root, p)
        print("saved")
        return 0
    if args.serve:
        return serve(root, args.port)
    data = gather(root)
    if args.text:
        print(text(data))
        return 0
    out = main_checkout(root) / ".fw/progress.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page(data), encoding="utf-8", newline="\n")
    print(f"wrote {out}" + (f"  publish it at {p['progressUrl']}" if p.get("progressUrl") else ""))
    return 0


# ---------- cost ----------

START_TARGET, PEAK_TARGET = 25_000, 120_000


def transcripts(root, home):
    """Session files of this checkout, its lanes' worktrees, and their subagents."""
    want = re.sub(r"[^A-Za-z0-9]", "-", str(root)).lower()
    base = home / "projects"
    if not base.exists():
        return []
    out = []
    for d in base.iterdir():
        # Windows paths differ in drive letter case between sessions
        name = d.name.lower()
        if name == want or name.startswith((want + "--claude-worktrees-", want + "--fw-")):
            out += sorted(d.rglob("*.jsonl"))
    return out


def read_transcript(path, seen):
    calls, label, kind = [], None, "session"
    meta = path.with_name(path.name[:-6] + ".meta.json")
    if meta.exists():
        try:
            kind = json.loads(meta.read_text(encoding="utf-8")).get("agentType", "agent")
        except ValueError:
            kind = "agent"
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "user" and label is None:
            content = e.get("message", {}).get("content")
            words = content if isinstance(content, str) else json.dumps(content)
            if kind == "session":
                m = re.search(r"/app-[a-z]+", words)
                label = m[0] if m else None
            else:
                m = re.search(rf"feat/({ID})", words) or re.search(rf"\b({ID})\b", words)
                label = m[1] if m else None
        u = e.get("message", {}).get("usage") if e.get("type") == "assistant" else None
        if u and e["message"].get("id") not in seen:
            seen.add(e["message"].get("id"))
            calls.append((u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                          + u.get("cache_creation_input_tokens", 0), u.get("output_tokens", 0)))
    return kind, label or "other", calls


_cache = {}


def read_all(root, home):
    """Every transcript once; unchanged since last time is not read again."""
    files = transcripts(root, home)
    stamp = tuple((str(f), f.stat().st_size) for f in files)
    if _cache.get("stamp") != stamp:
        seen = set()
        _cache.update(stamp=stamp, rows=[read_transcript(f, seen) for f in files])
    return _cache["rows"]


def wave_costs(root, home=None):
    """Lane tokens per wave. A feature counts for the wave that started it last."""
    waves = [{"ids": h["ids"], "in": 0, "out": 0} for h in history(root) if h["result"] == "wave"]
    of = {i: w for w in waves for i in w["ids"]}
    if waves:
        for kind, label, calls in read_all(root, home or Path.home() / ".claude"):
            if kind != "session" and label in of:
                of[label]["in"] += sum(c[0] for c in calls)
                of[label]["out"] += sum(c[1] for c in calls)
    return [w for w in waves if w["in"]]       # planned but never started: not a wave


def cmd_cost(root, p, args):
    root = main_checkout(root)
    home = Path(args.home) if args.home else Path.home() / ".claude"
    rows = {}
    for kind, label, calls in read_all(root, home):
        if calls:
            r = rows.setdefault((label, kind), {"runs": 0, "start": 0, "peak": 0, "in": 0, "out": 0})
            r["runs"] += 1
            r["start"] = max(r["start"], calls[0][0])
            r["peak"] = max(r["peak"], *(c[0] for c in calls))
            r["in"] += sum(c[0] for c in calls)
            r["out"] += sum(c[1] for c in calls)
    if not rows:
        print("no transcripts for this project yet")
        return 0
    print(f"{'what':<14}{'by':<18}{'runs':>5}{'start':>8}{'peak':>8}{'input':>10}{'output':>9}")
    notes = []
    for (label, kind), r in sorted(rows.items(), key=lambda x: -x[1]["in"]):
        print(f"{label:<14}{kind:<18}{r['runs']:>5}{r['start'] // 1000:>7}k{r['peak'] // 1000:>7}k"
              f"{r['in'] // 1000:>9}k{r['out'] // 1000:>8}k")
        if kind == "builder" and r["start"] > START_TARGET:
            notes.append(f"{label}: started at {r['start'] // 1000}k (target {START_TARGET // 1000}k)")
        if r["peak"] > PEAK_TARGET:
            notes.append(f"{label}: peaked at {r['peak'] // 1000}k (target {PEAK_TARGET // 1000}k)")
    total = sum(r["in"] for r in rows.values())
    print(f"total input {total // 1000}k, output {sum(r['out'] for r in rows.values()) // 1000}k "
          "(input counts every call, mostly cheap cache reads)")
    for i, w in enumerate(wave_costs(root, home), 1):
        print(f"wave {i}: {', '.join(w['ids'])}  input {w['in'] // 1000}k, output {w['out'] // 1000}k")
    worst = max(rows.items(), key=lambda x: x[1]["in"])
    print(f"largest: {worst[0][0]} by {worst[0][1]}, {100 * worst[1]['in'] // max(1, total)}% of all input")
    past = merges(root)
    done = Counter(h["result"] for h in past)
    redo = Counter(h["id"] for h in past if h["result"] not in ("merged", "pr"))
    fixes = run_git("log", "--oneline", "--no-merges", "--grep=^fix", p["base"], cwd=root).stdout.count("\n")
    print(f"quality: {done.get('merged', 0)} merged, sent back {sum(redo.values())}"
          + (f" ({', '.join(f'{k} {v}x' for k, v in redo.most_common(5))})" if redo else "")
          + f", fix commits {fixes}")
    serious = sum(h["result"] == "review" for h in history(root))
    back = run_git("log", "-p", "-U0", "--no-merges", "--format=", p["base"], "--", "docs/modules", cwd=root).stdout
    reopened = len(re.findall(r"^-status: done.*\n\+status: (?:planned|in-progress)", back, re.M))
    print(f"serious review findings {serious}, features reopened {reopened}, rules stepped past {len(overrides(root))}")
    for n in notes[:5]:
        print("note", n)
    return 0


# ---------- guide ----------

ORDER = ["setup", "start", "design", "look", "plan", "build", "finish", "check", "ship", "change", "explore", "help"]
OPEN, CLOSE = "<!-- skills: generated by fw guide -->", "<!-- /skills -->"


def skill_entries(root):
    found = {}
    for f in sorted((root / ".claude/skills").glob("*/SKILL.md")):
        t = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        name = re.search(r"^name:\s*(.+)$", t, re.M)
        about = re.search(r"^description:\s*(.+)$", t, re.M)
        if not name or not about:
            raise Stop(f"{f.relative_to(root)}: no name or description")
        ends = " ".join(section(t, "Ends with").split())
        asks = re.findall(r"^- \*\*(Needed|Helpful):\*\*\s*(.+)$", section(t, "Inputs"), re.M)
        lines = [f"### /{name[1].strip()}", about[1].strip(), ""]
        lines += [f"- {k}: {v.strip()}" for k, v in asks]
        if ends:
            lines.append(f"- Ends with: {ends}")
        found[name[1].strip()] = "\n".join(lines)
    key = {f"app-{n}": i for i, n in enumerate(ORDER)}
    return "\n\n".join(found[n] for n in sorted(found, key=lambda n: (key.get(n, 99), n)))


def cmd_guide(root, _, args):
    f = root / "GUIDE.md"
    old = f.read_text(encoding="utf-8").replace("\r\n", "\n")
    if OPEN not in old or CLOSE not in old:
        raise Stop("GUIDE.md has no place for the skills (markers missing)")
    head, rest = old.split(OPEN, 1)
    new = f"{head}{OPEN}\n\n{skill_entries(root)}\n\n{CLOSE}{rest.split(CLOSE, 1)[1]}"
    if args.check:
        print("guide is current" if new == old else "GUIDE.md is out of date: run fw guide")
        return 0 if new == old else 1
    f.write_text(new, encoding="utf-8", newline="\n")
    print("wrote GUIDE.md")
    return 0
