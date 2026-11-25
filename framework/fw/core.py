"""Shared pieces: git, project.json, feature files, plan.md, lanes."""
import io
import json
import re
import subprocess
import tarfile
import time
from dataclasses import dataclass, field
from pathlib import Path

STATUSES = ("planned", "in-progress", "done", "dropped")
CARE = ("critical", "novel", "signature")
KINDS = ("test", "measure", "judge")
TIERS = ("poc", "personal", "standard", "production")
LANES = {"poc": 1, "personal": 3, "standard": 4, "production": 4}
ID = r"[A-Z][A-Z0-9]*-\d+"


class Stop(Exception):
    """A problem to show the user as one short message."""

    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


def run_git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          encoding="utf-8", errors="replace")


def git(*args, cwd=None):
    r = run_git(*args, cwd=cwd)
    if r.returncode:
        raise Stop(f"git {' '.join(args[:3])} failed: {(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout.strip()


def find_root(start=None):
    r = run_git("rev-parse", "--show-toplevel", cwd=start)
    if r.returncode:
        raise Stop("not a git repository")
    return Path(r.stdout.strip())


def main_checkout(root):
    """The main worktree, even when called from a lane."""
    return Path(git("worktree", "list", "--porcelain", cwd=root).splitlines()[0][len("worktree "):])


def load_project(root):
    path = root / "project.json"
    if not path.exists():
        raise Stop("no project.json here: run /app-start first")
    try:
        p = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise Stop(f"project.json is not valid JSON: {e}")
    if p.get("tier") not in TIERS:
        raise Stop(f"project.json: tier must be one of {', '.join(TIERS)}")
    p.setdefault("base", "main")
    for key in ("stage", "lanes", "models", "modules", "gates", "moduleDeps"):
        p.setdefault(key, {})
    p.setdefault("hotspots", [])
    return p


def save_project(root, p):
    (root / "project.json").write_text(
        json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


# ---------- features ----------

@dataclass
class Feature:
    path: str
    meta: dict
    body: str
    problems: list = field(default_factory=list)

    @property
    def id(self):
        return str(self.meta.get("id", ""))

    @property
    def title(self):
        return str(self.meta.get("title", ""))

    @property
    def status(self):
        return self.meta.get("status", "planned")

    @property
    def group(self):
        return self.meta.get("group", "")

    @property
    def size(self):
        return self.meta.get("size", "M")

    @property
    def module(self):
        return self.meta.get("module", "")

    def _list(self, key):
        v = self.meta.get(key, [])
        return v if isinstance(v, list) else [v] if v else []

    @property
    def deps(self):
        return self._list("deps")

    @property
    def touches(self):
        return self._list("touches")

    @property
    def care(self):
        return self._list("care")

    @property
    def covers(self):
        return self._list("covers")

    def criteria(self):
        """[(number, kind)] from the acceptance criteria."""
        body = re.split(r"^## Evidence", self.body, flags=re.M)[0]
        return [(int(m[1]), m[2] or "test") for m in
                re.finditer(r"^- AC-(\d+)(?:\s+\[(\w+)\])?", body, re.M)]


def parse_feature(path, text):
    text = text.replace("\r\n", "\n").lstrip("﻿")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        return Feature(path, {}, text, ["no front matter"])
    meta, problems = {}, []
    for line in m[1].splitlines():
        line = re.sub(r"\s+#.*$", "", line).strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            problems.append(f"cannot read line '{line}'")
            continue
        value = value.strip()
        if value.startswith("["):
            if not value.endswith("]"):
                problems.append(f"{key.strip()}: list must be on one line")
            value = [v.strip().strip("\"'") for v in value.strip("[]").split(",") if v.strip()]
        elif len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip()] = value
    return Feature(path, meta, m[2], problems)


FEATURE_PATH = re.compile(r"docs/modules/[^/]+/features/[^/]+\.md$")


def features_in_tree(root):
    return [parse_feature(p.relative_to(root).as_posix(), p.read_text(encoding="utf-8"))
            for p in sorted(root.glob("docs/modules/*/features/*.md"))]


def features_at(root, ref):
    """Feature files at a git ref, in one git call."""
    r = subprocess.run(["git", "archive", "--format=tar", ref, "docs/modules"],
                       cwd=root, capture_output=True)
    if r.returncode:
        if run_git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}", cwd=root).returncode:
            raise Stop(f"no such branch or commit: {ref}")
        return []
    out = []
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tar:
        for member in tar:
            if member.isfile() and FEATURE_PATH.search(member.name):
                data = tar.extractfile(member).read().decode("utf-8", "replace")
                out.append(parse_feature(member.name, data))
    return out


def by_id(features):
    return {f.id: f for f in features if f.id}


# ---------- plan.md ----------

def parse_plan(text):
    """{group: {milestone, after, exit}}, {milestone: exit}, covered criteria."""
    groups, milestones, covers = {}, {}, set()
    current = milestone = None
    for line in text.replace("\r\n", "\n").splitlines():
        if m := re.match(r"##\s+(M\d+)\b", line):
            milestone, current = m[1], None
            milestones[milestone] = {"exit": ""}
        elif m := re.match(r"###\s+(BG-\d+)\b", line):
            current = m[1]
            groups[current] = {"milestone": milestone, "after": [], "exit": ""}
        elif m := re.match(r"(after|exit|covers):\s*(.*)", line.strip(), re.I):
            key, value = m[1].lower(), m[2].strip()
            if key == "covers":
                covers |= set(re.findall(r"SC-\d+", value))
            elif key == "after" and current:
                groups[current]["after"] = re.findall(r"BG-\d+", value)
            elif key == "exit" and (current or milestone):
                (groups[current] if current else milestones[milestone])["exit"] = value
    return groups, milestones, covers


def load_plan(root):
    p = root / "docs/plan.md"
    return parse_plan(p.read_text(encoding="utf-8") if p.exists() else "")


def group_number(group):
    m = re.search(r"\d+", group or "")
    return int(m[0]) if m else 999


# ---------- globs and modules ----------

def glob_regex(glob):
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif glob[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + r"\Z")


def touched_modules(p, files):
    """Modules the files belong to. A file outside every module means all of them."""
    touched = set()
    for f in files:
        if f.startswith("docs/") or f in ("project.json", "README.md"):
            continue
        owners = {m for m, globs in p["modules"].items()
                  if any(glob_regex(g).match(f) for g in globs)}
        if not owners:
            return set(p["modules"])
        touched |= owners
    return touched


def with_dependents(p, modules):
    out = set(modules)
    while True:
        more = {m for m, deps in p["moduleDeps"].items() if out & set(deps)} - out
        if not more:
            return out
        out |= more


# ---------- lanes ----------

@dataclass
class Lane:
    id: str
    branch: str
    worktree: Path | None
    state: str          # running, stalled, finished
    why: str
    features: list      # features this branch changed, as they are on it


def worktrees(root):
    """{branch: path} for every checked-out branch."""
    out, path = {}, None
    for line in git("worktree", "list", "--porcelain", cwd=root).splitlines():
        if line.startswith("worktree "):
            path = Path(line[9:])
        elif line.startswith("branch refs/heads/"):
            out[line[len("branch refs/heads/"):]] = path
    return out


def last_activity(root, branch):
    """When the branch last moved. A new branch has an old commit but a new log."""
    log = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root)) / "logs/refs/heads" / branch
    if log.exists():
        return log.stat().st_mtime
    return int(git("log", "-1", "--format=%ct", branch, cwd=root))


def lanes(root, p, base_features):
    done = {f.id for f in base_features if f.status == "done"}
    trees = worktrees(root)
    stale = p["lanes"].get("staleMinutes", 30) * 60
    out = []
    names = git("for-each-ref", "--format=%(refname:short)", "refs/heads/feat/", cwd=root)
    for branch in names.split():
        m = re.match(rf"feat/({ID})", branch)
        if not m:
            continue
        fid, tree = m[1], trees.get(branch)
        ahead = int(git("rev-list", "--count", f"{p['base']}..{branch}", cwd=root))
        if not ahead and fid in done:
            continue                        # merged, waiting for clean-up
        here = features_at(root, branch)
        # against where the lane started: base may have moved on since
        began = by_id(features_at(root, git("merge-base", p["base"], branch, cwd=root)))
        changed = [f for f in here
                   if f.id not in began or f.status != began[f.id].status]
        mine = by_id(here).get(fid)
        age = time.time() - last_activity(root, branch)
        dirty = bool(tree and tree.exists()
                     and git("status", "--porcelain", cwd=tree))
        if not ahead and not dirty and age > stale:
            # F0: a lane can exit cleanly having committed nothing
            state, why = "stalled", "no commits"
        elif mine and mine.status == "done" and ahead:
            state, why = ("stalled", "done but has uncommitted changes") if dirty else ("finished", "")
        elif not tree:
            state, why = "stalled", "no worktree"
        elif age > stale:
            state, why = "stalled", f"last active {int(age // 60)} min ago"
        else:
            state, why = "running", f"active {int(age // 60)} min ago"
        out.append(Lane(fid, branch, tree, state, why, changed))
    return out


RUNNERS = ("agents", "sessions")
DIAL_ROWS = ("docs", "modules", "decisions", "tests", "review", "ci", "environments", "data", "monitoring")


def dial(p, row, module=""):
    """The tier that applies to one row, for one module or the whole app."""
    d = p.get("dials", {})
    return d.get(f"modules.{module}.{row}") or d.get(row) or p["tier"]


def setting_problems(p):
    out = []
    for key, tier in p.get("dials", {}).items():
        parts = key.split(".")
        row = parts[-1]
        if row not in DIAL_ROWS or len(parts) not in (1, 3) or (len(parts) == 3 and parts[0] != "modules"):
            out.append(f"dial '{key}': use a row ({', '.join(DIAL_ROWS)}) or modules.<module>.<row>")
        if tier not in TIERS:
            out.append(f"dial '{key}': '{tier}' is not a tier")
    if p["lanes"].get("runner", "agents") not in RUNNERS:
        out.append(f"lanes.runner must be one of {', '.join(RUNNERS)}")
    if p["lanes"].get("merge", "local") not in ("local", "pr"):
        out.append("lanes.merge must be local or pr")
    return out


def override(root, rule, detail=""):
    """Remember that a default was stepped past, so one that is often in the way shows up."""
    f = main_checkout(root) / ".fw/overrides.jsonl"
    f.parent.mkdir(exist_ok=True)
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"rule": rule, "detail": detail, "at": int(time.time())}) + "\n")


def overrides(root):
    f = main_checkout(root) / ".fw/overrides.jsonl"
    if not f.exists():
        return []
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x]


def merges(root):
    """History entries that are merge attempts."""
    return [h for h in history(root) if h["result"] not in ("wave", "lane-gate", "review")]


def history(root):
    f = main_checkout(root) / ".fw/merges.jsonl"
    if not f.exists():
        return []
    return [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line]


def record(root, **entry):
    f = main_checkout(root) / ".fw/merges.jsonl"
    f.parent.mkdir(exist_ok=True)
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def log_decision(root, title, why):
    """One line in the project decision log, newest last."""
    f = root / "docs/decisions.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    old = f.read_text(encoding="utf-8") if f.exists() else "# Decisions\n"
    f.write_text(old.rstrip("\n") + f"\n\n## {time.strftime('%Y-%m-%d')} · {title}\nWhy: {why}\n",
                 encoding="utf-8", newline="\n")
    return f
