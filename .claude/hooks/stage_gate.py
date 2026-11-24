"""PreToolUse hook: no app code on the main line before the plan is approved.

Prevents accidents; not a security boundary. Anything unexpected lets the edit through.
Lift it with: fw stage --unlock
"""
import json
import subprocess
import sys
from pathlib import Path

FREE_DIRS = ("docs", ".claude", ".githooks", "framework", ".fw")
BUILDING = ("build", "check", "ship")


def reason(data):
    tool = data.get("tool_input", {})
    raw = tool.get("file_path") or tool.get("notebook_path")
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = Path(data.get("cwd", ".")) / path
    path = path.resolve()
    root = next((d for d in path.parents if (d / "project.json").is_file()), None)
    if root is None:
        return None
    rel = path.relative_to(root)
    if rel.parts[0] in FREE_DIRS or (len(rel.parts) == 1 and
                                     (path.suffix == ".md" or rel.name in ("project.json", ".gitignore", ".gitattributes"))):
        return None
    p = json.loads((root / "project.json").read_text(encoding="utf-8-sig"))
    if p.get("tier") == "poc" or p.get("unlocked"):
        return None
    if any(s in BUILDING for s in p.get("stage", {}).values()):
        return None
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=root,
                            capture_output=True, encoding="utf-8").stdout.strip()
    if branch.startswith("explore/"):
        return None
    return (f"The plan is not approved yet, so app code ({rel.as_posix()}) waits. "
            "Finish planning, use /app-explore, or lift this with: fw stage --unlock")


if __name__ == "__main__":
    try:
        why = reason(json.load(sys.stdin))
    except Exception:  # a broken hook must never block work
        why = None
    if why:
        print(why, file=sys.stderr)
        sys.exit(2)
