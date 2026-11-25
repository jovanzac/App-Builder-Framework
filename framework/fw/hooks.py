"""Git hooks: fw hook pre-commit, fw hook commit-msg <file>."""
import re
import subprocess
from pathlib import Path

from fw.core import Stop, git, load_project, run_git

SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{60,})")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{32,}")),
    ("Google key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{20,}")),
    ("Stripe key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{20,}")),
]
SECRET_FILES = re.compile(r"(^|/)(\.env(\.(?!example$|sample$|template$)[^/]+)?|id_(rsa|ed25519|ecdsa)|[^/]+\.(pem|p12|pfx|key))$")
TYPES = "feat|fix|docs|chore|test|refactor|perf|build|ci|style|revert|merge"
MESSAGE = re.compile(rf"(?:(?:{TYPES})(?:\([^)]+\))?!?: \S|Merge |Revert |fixup! |squash! )")


def tracked_secrets(root):
    """Secrets in any tracked file; the framework's own files hold the patterns."""
    out = []
    for n in git("ls-files", "-z", cwd=root).split("\0"):
        if not n or n.startswith("framework/"):
            continue
        if SECRET_FILES.search(n):
            out.append(f"{n}: looks like a secret file")
        f = Path(root) / n
        try:
            if f.stat().st_size > 2_000_000:
                continue
            body = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        out += [f"{n}: contains what looks like a {what}" for what, rx in SECRETS if rx.search(body)]
    return out


def exploring(root):
    return git("branch", "--show-current", cwd=root).startswith("explore/")


def pre_commit(root):
    problems = []
    names = [n for n in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z", cwd=root).split("\0") if n]
    for n in names:
        if SECRET_FILES.search(n):
            problems.append(f"{n}: looks like a secret file")
    diff = run_git("-c", "core.quotePath=false", "diff", "--cached", "-U0", "--no-color",
                   "--no-ext-diff", "--diff-filter=ACMR", cwd=root).stdout
    current = ""
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:].rstrip("\t")
        elif line.startswith("+"):
            # the value itself is never printed
            problems += [f"{current}: contains what looks like a {what}" for what, rx in SECRETS if rx.search(line)]
    if not exploring(root):
        for n in names:
            if n.endswith(".md"):
                blob = subprocess.run(["git", "show", f":{n}"], cwd=root, capture_output=True).stdout
                try:
                    blob.decode("utf-8")
                except UnicodeDecodeError:
                    problems.append(f"{n}: not UTF-8")
        for row in git("diff", "--cached", "--numstat", "--no-renames", cwd=root).splitlines():
            added, removed, path = row.split("\t", 2)
            if path.rsplit("/", 1)[-1] == "decisions.md" and removed not in ("0", "-"):
                problems.append(f"{path}: decision logs only gain lines ({removed} removed)")
    return sorted(set(problems))


def commit_msg(root, path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    first = next((x for x in text.splitlines() if x.strip() and not x.startswith("#")), "")
    if exploring(root):
        return []
    if not MESSAGE.match(first):
        return [f"message should start like 'feat: …' ({TYPES.replace('|', ', ')})"]
    try:
        p = load_project(root)
    except Stop:
        return []                           # framework repo, or before /app-start
    merging = run_git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=root).returncode == 0
    on_base = git("branch", "--show-current", cwd=root) == p["base"]
    if on_base and p["tier"] != "poc" and not merging and not re.match(r"(docs|chore)[(:!]", first):
        return [f"only docs and chore commits go straight to {p['base']}; use a branch"]
    return []


def cmd_hook(root, args):
    if args.name == "pre-commit":
        problems = pre_commit(root)
    else:
        if not args.file:
            raise Stop("commit-msg needs the message file")
        problems = commit_msg(root, args.file)
    for x in problems:
        print("BLOCKED", x)
    return 1 if problems else 0
