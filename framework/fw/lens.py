"""fw lens, fw lesson, and the watch list at merge. Scripts pick the specialist, not memory."""
import re
import time

from fw.core import ID, Stop, by_id, features_at, features_in_tree, git, glob_regex, main_checkout
from fw.setup import KIT

# file name -> language pack
LANGS = [
    (r"\.py$", "python"), (r"\.(ts|js|mjs|cjs)$", "typescript"), (r"\.(tsx|jsx)$", "react"),
    (r"\.(vue|svelte)$", "vue"), (r"\.go$", "go"), (r"\.rs$", "rust"), (r"\.(java)$", "java"),
    (r"\.(kt|kts)$", "kotlin"), (r"\.swift$", "swift"), (r"\.dart$", "flutter"), (r"\.cs$", "csharp"),
    (r"\.(c|cc|cpp|cxx|h|hpp)$", "cpp"), (r"\.php$", "php"), (r"\.rb$", "ruby"),
    (r"\.sql$|(^|/)migrations?/|schema\.prisma$", "sql"),
    (r"(^|/)(Dockerfile|compose[^/]*\.ya?ml|docker-compose[^/]*)|\.tf$|(^|/)k8s/", "docker"),
]
# words in the feature or the changed lines -> guide, in order of how much they matter
TOPICS = [
    ("security", r"sign.?in|sign.?up|log.?in|password|session|token|auth|permission|role|owner|secret|encrypt|upload|payment|card|invoice|personal|privacy|webhook|csrf|cookie|sanitiz|untrusted|admin"),
    ("data", r"database|sqlite|postgres|mysql|sql\b|migrat|schema|transaction|concurren|parallel|lock|race|queue|persist|save|store|backup|file format|cache|ledger|import|export|csv|at once|same time"),
    ("ai", r"\bllm\b|prompt|embedding|\brag\b|chatbot|language model|agent loop|\bmcp\b|anthropic|openai|completion"),
    ("ml", r"train(ing|ed)?\b|dataset|classif|regression model|accuracy|inference|feature engineering|pytorch|sklearn|forecast"),
    ("boundaries", r"\bapi\b|endpoint|http|contract|openapi|graphql|rpc|event bus|message|integration|adapter|third.?party|client library|module interface"),
    ("interface", r"screen|page|button|form\b|dialog|layout|mobile|keyboard|accessib|\bui\b|view\b|game|animation|touch|chart|css|html"),
    ("design", r"look|feel|visual|brand|typograph|colou?r|theme|delight|beautiful|style guide|landing"),
    ("performance", r"\bfast\b|latency|throughput|\bp9\d\b|\bms\b|memory|100k|million|benchmark|slow|optimi"),
    ("release", r"deploy|rollback|docker|container|pipeline|monitor|alert|observab|environment variable|health ?check"),
    ("change", r"refactor|rename|replace|legacy|rewrite|deprecat|clean.?up|extract|move (the )?code"),
]
LENS_OF = {"security": "security", "data": "data and concurrency", "ai": "AI features", "ml": "ML",
           "boundaries": "contracts", "interface": "interaction and access", "design": "experience",
           "performance": "performance", "release": "operations", "change": "behaviour kept"}


def pick(text, files, traits=(), limit=4):
    """(guides, language packs, review lenses) for a piece of work."""
    langs = []
    for f in files:
        for rx, name in LANGS:
            if re.search(rx, f) and name not in langs:
                langs.append(name)
    if any(re.search(r"\.(css|scss|html|vue|svelte|tsx|jsx)$", f) for f in files):
        text += " screen"
    if "react" in langs and "typescript" not in langs:
        langs.append("typescript")
    scored = []
    for order, (guide, rx) in enumerate(TOPICS):
        n = len(re.findall(rx, text, re.I))
        if n:
            scored.append((-min(n, 4), order, guide))
    if {"accounts", "sensitive-data", "payments", "public"} & set(traits) and "security" not in [g for *_, g in scored] \
            and re.search(r"api|page|form|endpoint|request|route", text, re.I):
        scored.append((-1, 0, "security"))
    chosen = [g for *_, g in sorted(scored)]
    guides = ["tests-errors"] + chosen[:limit - 1]
    return guides, langs[:3], [LENS_OF[g] for g in chosen[:3]]


def exists(rel):
    return (KIT / "guides" / rel).exists()


def changed(root, base):
    r = git("merge-base", base, "HEAD", cwd=root)
    names = git("diff", "--name-only", r, cwd=root).splitlines()
    names += git("ls-files", "--others", "--exclude-standard", cwd=root).splitlines()
    return sorted({n for n in names if not n.startswith(("docs/", "framework/", ".claude/"))})


def module_files(root, p, module):
    rx = [glob_regex(g) for g in p["modules"].get(module, [])]
    return [f for f in git("ls-files", cwd=root).splitlines() if any(r.match(f) for r in rx)]


def for_feature(root, p, f):
    files = module_files(root, p, f.module)
    if not files:
        files = [x for x in git("ls-files", cwd=root).splitlines()
                 if not x.startswith(("docs/", "framework/", ".claude/", ".githooks/"))]
    body = re.sub(r"^## (Notes|Evidence|Questions).*?(?=^## |\Z)", "", f.body, flags=re.S | re.M)
    return pick(f"{f.title}\n{body}\n{' '.join(f.touches)}", files, p.get("traits", []))


# what a kind of work always needs, before the topics
KINDS = {"feature": ["tests-errors"], "bug": ["debugging", "tests-errors"], "change": ["change", "tests-errors"],
         "review": ["tests-errors", "code"]}


def cmd_lens(root, p, args):
    """Prints the pages themselves: a page that has to be opened does not get read."""
    kind = args.kind or ("feature" if args.id else "review" if not args.files else "feature")
    if args.id:
        f = by_id(features_in_tree(root)).get(args.id) or by_id(features_at(root, p["base"])).get(args.id)
        if not f:
            raise Stop(f"no feature {args.id} (for other work: fw lens --files <files> --kind bug)")
        guides, langs, lenses = for_feature(root, p, f)
    else:
        files = args.files or changed(root, p["base"])
        lane = re.match(rf"feat/({ID})", git("branch", "--show-current", cwd=root))
        f = by_id(features_in_tree(root)).get(lane[1]) if lane else None
        if args.files:
            text = ""
            for x in files:
                path = root / x
                for q in sorted(path.rglob("*")) if path.is_dir() else [path]:
                    if q.is_file() and q.stat().st_size < 200_000 and "__pycache__" not in q.parts:
                        text += q.read_text(encoding="utf-8", errors="ignore")
                        if path.is_dir():
                            files = files + [q.relative_to(root).as_posix()]
        else:
            diff = git("diff", "-U0", git("merge-base", p["base"], "HEAD", cwd=root), "--", *files, cwd=root) if files else ""
            text = "\n".join(x[1:] for x in diff.splitlines() if x.startswith("+") and not x.startswith("+++"))
        guides, langs, lenses = pick((f"{f.title}\n{f.body}" if f else "") + text[:60000], files, p.get("traits", []))
    first = KINDS[kind]
    guides = first + [g for g in guides if g not in first][:3]
    print("review lenses: " + (", ".join(lenses) or "general"))
    pages = [f"{g}.md" for g in guides] + [f"lang/{x}.md" for x in langs if exists(f"lang/{x}.md")]
    # the look the user chose binds every screen, so it comes with the design pages
    look = root / "docs/design/system.md"
    look = look if look.exists() and {"design", "interface"} & set(guides) else None
    if args.names:
        print("\n".join([f"framework/guides/{x}" for x in pages] + (["docs/design/system.md"] if look else [])))
        return 0
    lessons = root / "docs/lessons.md"
    if lessons.exists():
        print("\n" + lessons.read_text(encoding="utf-8").strip())
    for x in pages:
        print("\n" + (KIT / "guides" / x).read_text(encoding="utf-8").strip())
    if look:
        print("\n" + look.read_text(encoding="utf-8").strip())
    return 0


# ---------- lessons ----------

def cmd_lesson(root, p, args):
    """A mistake worth not repeating. Every lane reads the file, so it stays short."""
    text = " ".join(args.text.split())
    if not text:
        raise Stop("what was learned?")
    f = root / "docs/lessons.md"
    old = f.read_text(encoding="utf-8") if f.exists() else "# Lessons\n\nRead by every lane. One line each: what to do, because of what.\n\n"
    lines = [x for x in old.splitlines() if x.startswith("- ")]
    if any(text.lower() in x.lower() for x in lines):
        print("already there")
        return 0
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(old.rstrip("\n") + f"\n- {text} ({time.strftime('%Y-%m-%d')})\n".replace("\n\n- ", "\n- "),
                 encoding="utf-8", newline="\n")
    print(f"{len(lines) + 1} lessons" + ("  note: over 30, merge or drop some" if len(lines) >= 30 else ""))
    return 0


# ---------- watch list ----------

TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)/|(^|/)test_[^/]+$|[._-](test|spec)\.[a-z]+$|Tests?\.(java|kt|cs|swift)$")
SKIPPED = re.compile(r"@(?:unittest\.)?skip|pytest\.mark\.(?:skip|xfail)|\.skipTest\(|\b(?:it|test|describe)\.(?:skip|only|todo)\b|\bx(?:it|describe)\(|\bf(?:it|describe)\(|@Disabled|@Ignore\b|t\.Skip\(|#\[ignore\]")
SILENCED = re.compile(r"#\s*noqa|#\s*type:\s*ignore|#\s*pyright:\s*ignore|eslint-disable|@ts-(?:ignore|nocheck|expect-error)|//\s*nolint|#\[allow\(|@Suppress(?:Warnings)?\b|pragma: no cover|NOSONAR|rubocop:disable")
CONFIG = re.compile(r"(^|/)(\.eslintrc[^/]*|eslint\.config\.[a-z]+|tsconfig[^/]*\.json|pyproject\.toml|setup\.cfg|\.?ruff\.toml|mypy\.ini|pyrightconfig\.json|biome\.json|\.golangci\.ya?ml|clippy\.toml|\.prettierrc[^/]*|detekt\.ya?ml|\.swiftlint\.yml|phpstan\.neon|jest\.config\.[a-z]+|vitest\.config\.[a-z]+|\.github/workflows/[^/]+)$")
LEFT = re.compile(r"\bconsole\.log\(|\bdebugger\b|\bbreakpoint\(\)|\bpdb\.set_trace|\bdbg!\(|\bvar_dump\(|\b(?:TODO|FIXME|HACK)\b")
WEAKER = re.compile(r'"strict"\s*:\s*false|\bignore\b|\bexclude\b|\bdisable|\boff\b|"warn"|fail_under|threshold|continue-on-error', re.I)


def watch(root, base, end="HEAD"):
    """(needs a reason, worth a look) in what a lane changed."""
    hard, soft = [], []
    start = git("merge-base", base, end, cwd=root)
    for row in git("diff", "--name-status", "--find-renames", start, end, cwd=root).splitlines():
        kind, *names = row.split("\t")
        if kind == "D" and TEST_FILE.search(names[0]):
            hard.append(f"test file deleted: {names[0]}")
        if CONFIG.search(names[-1]) and kind != "A":
            soft.append(f"check settings changed: {names[-1]}")
        if names[-1] == "project.json":
            diff = git("diff", "-U0", start, end, "--", "project.json", cwd=root)
            if gates_weaker(root, start, end):
                hard.append("gates in project.json have fewer steps")
            elif re.search(r'^[-+].*"(gates|quick|affected|full)"', diff, re.M):
                soft.append("gates in project.json changed")
    name, removed, added = "", {}, {}
    diff = git("-c", "core.quotePath=false", "diff", "-U0", "--no-color", "--find-renames", start, end, "--",
               ".", ":!framework", ":!docs", ":!*.md", ":!*.lock", ":!package-lock.json", cwd=root)
    for line in diff.splitlines():
        if line.startswith("+++ "):
            name = line[6:].rstrip("\t")
        elif line.startswith("+"):
            if TEST_FILE.search(name) and SKIPPED.search(line):
                hard.append(f"test skipped or narrowed: {name}: {line[1:].strip()[:70]}")
            if SILENCED.search(line):
                soft.append(f"check silenced: {name}: {line[1:].strip()[:70]}")
            if not TEST_FILE.search(name) and LEFT.search(line):
                soft.append(f"left behind: {name}: {line[1:].strip()[:70]}")
            if CONFIG.search(name) and WEAKER.search(line):
                soft.append(f"may loosen a check: {name}: {line[1:].strip()[:70]}")
            for m in re.findall(r"\bdef (test_\w+)|\b(?:it|test)\(\s*['\"`]([^'\"`]+)|fun `?(test\w*)|func (Test\w+)", line):
                added[next(x for x in m if x)] = name
        elif line.startswith("-") and not line.startswith("---"):
            for m in re.findall(r"\bdef (test_\w+)|\b(?:it|test)\(\s*['\"`]([^'\"`]+)|fun `?(test\w*)|func (Test\w+)", line):
                removed[next(x for x in m if x)] = name
    for test, where in removed.items():
        if test not in added:
            hard.append(f"test removed or renamed: {test}" + (f" ({where})" if where and where != "ev/null" else ""))
    return sorted(set(hard)), sorted(set(soft))


def gates_weaker(root, start, end):
    import json

    def count(ref):
        try:
            return {k: len(v or []) for k, v in json.loads(git("show", f"{ref}:project.json", cwd=root)).get("gates", {}).items()}
        except (Stop, ValueError):
            return {}

    before, after = count(start), count(end)
    return any(after.get(k, 0) < n for k, n in before.items())


def unused(root):
    """Guides nothing names; for the tests."""
    return [g.stem for g in (KIT / "guides").glob("*.md")]


__all__ = ["cmd_lens", "cmd_lesson", "for_feature", "main_checkout", "watch"]
