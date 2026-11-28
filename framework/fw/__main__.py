"""The fw command line. Standard library only."""
import argparse
import sys
from pathlib import Path

# run as a folder ("python framework/fw"): import fw.* from its parent
sys.path[0] = str(Path(__file__).resolve().parent.parent)
sys.dont_write_bytecode = True

from fw import building, hooks, lens, look, planning, project, release, report, setup, shot  # noqa: E402
from fw.core import Stop, find_root, load_project  # noqa: E402


def parser():
    ap = argparse.ArgumentParser(prog="fw")
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("doctor", help="is this machine and repo ready to build")
    a.add_argument("--fix", action="store_true", help="turn on the git hooks")
    a.add_argument("--live", action="store_true", help="also make one tiny model call")

    a = sub.add_parser("stage", help="show or advance the stage of a milestone")
    a.add_argument("milestone", nargs="?")
    a.add_argument("--advance", action="store_true")
    a.add_argument("--approved", action="store_true", help="the user said yes")
    a.add_argument("--skip", metavar="REASON", help="advance anyway, logged")
    a.add_argument("--unlock", action="store_true")
    a.add_argument("--lock", action="store_true")

    a = sub.add_parser("setup", help="once after cloning: the app's own remote, hooks, settings")
    a.add_argument("--remote", metavar="URL", help="the new app's repository, becomes origin (none: no origin)")
    a.add_argument("--settings", action="store_true", help="install the Claude settings")

    a = sub.add_parser("init", help="write project.json and the scope rule")
    a.add_argument("--name", required=True)
    a.add_argument("--tier", required=True)
    a.add_argument("--traits", help="comma separated")
    a.add_argument("--signature", action="append")
    a.add_argument("--fresh", action="store_true", help="own history in a clone of the framework")
    a.add_argument("--settings", action="store_true", help="install the Claude settings")

    sub.add_parser("scope", help="rewrite .claude/rules/scope.md from project.json")
    sub.add_parser("validate", help="check features, dependencies and build groups")

    a = sub.add_parser("wave", help="lanes to resume and features to start")
    a.add_argument("names", nargs="*", help="groups or features")
    a.add_argument("--lanes", type=int)
    a.add_argument("--allow-overlap", action="store_true")
    a.add_argument("--track", help="only features with this track")
    a.add_argument("--json", action="store_true")

    a = sub.add_parser("gate", help="run the project's checks")
    a.add_argument("level", choices=["quick", "affected", "full"])

    a = sub.add_parser("merge", help="merge finished lanes")
    a.add_argument("ids", nargs="*")
    a.add_argument("--approved", action="store_true", help="the user said yes (production)")
    a.add_argument("--waive", metavar="REASON", help="lower the evidence floor for one lane, logged")
    a.add_argument("--accept", metavar="REASON", help="accept the watch list of one lane, logged")

    a = sub.add_parser("resume", help="save a stopped lane and free its branch")
    a.add_argument("id")
    a.add_argument("--back", action="store_true", help="also a finished lane, to send it back to a builder")

    a = sub.add_parser("progress", help="write or serve the progress page")
    a.add_argument("--serve", action="store_true")
    a.add_argument("--port", type=int, default=8777)
    a.add_argument("--text", action="store_true")
    a.add_argument("--url", help="remember where the snapshot is published")

    a = sub.add_parser("shot", help="screenshot of a local page, with the browser already installed")
    a.add_argument("url", help="@path starts the app from project.json; or a local address or file")
    a.add_argument("--cookie", help="name=value, for signed-in pages")
    a.add_argument("out")
    a.add_argument("--size", default="390x844")

    a = sub.add_parser("look", help="the design directions in docs/design side by side, to choose from")
    a.add_argument("--shots", action="store_true", help="also every screen at phone and desktop, light and dark, into .fw/look/")
    a.add_argument("--open", action="store_true", help="open the page in the default browser")

    a = sub.add_parser("note", help="a reviewer found a serious design problem in a lane")
    a.add_argument("id")
    a.add_argument("--why")

    a = sub.add_parser("cost", help="tokens by feature and command, beside quality")
    a.add_argument("--home", help="Claude's folder, default ~/.claude")

    a = sub.add_parser("guide", help="refresh the skill entries in GUIDE.md")
    a.add_argument("--check", action="store_true")

    a = sub.add_parser("deploy", help="deploy or roll back, then smoke test")
    a.add_argument("--approved", action="store_true", help="the user said yes to this deploy")
    a.add_argument("--rollback", action="store_true")

    a = sub.add_parser("scale", help="show the gap to another tier, or apply it")
    a.add_argument("tier")
    a.add_argument("--apply", action="store_true")

    a = sub.add_parser("upgrade", help="take newer framework files")
    a.add_argument("--apply", action="store_true")
    a.add_argument("--branch", default="main")

    a = sub.add_parser("lens", help="the guides that fit a feature, some files or this branch, and the review lenses")
    a.add_argument("id", nargs="?")
    a.add_argument("--files", nargs="+", help="files or folders, for work without a feature")
    a.add_argument("--kind", choices=["feature", "bug", "change", "review"])
    a.add_argument("--names", action="store_true", help="names only")

    a = sub.add_parser("lesson", help="remember a mistake so no lane repeats it")
    a.add_argument("text")

    a = sub.add_parser("hook", help="used by the git hooks")
    a.add_argument("name", choices=["pre-commit", "commit-msg"])
    a.add_argument("file", nargs="?")
    return ap


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args()
    try:
        root = find_root()
        if args.cmd == "hook":
            return hooks.cmd_hook(root, args)
        if args.cmd == "doctor":
            return project.cmd_doctor(root, None, args)
        if args.cmd == "init":
            return setup.cmd_init(root, None, args)
        if args.cmd == "setup":
            return setup.cmd_setup(root, None, args)
        if args.cmd == "shot":
            return shot.cmd_shot(root, None, args)
        if args.cmd == "look":
            return look.cmd_look(root, None, args)
        if args.cmd == "guide":
            return report.cmd_guide(root, None, args)
        p = load_project(root)
        return {"lens": lens.cmd_lens, "lesson": lens.cmd_lesson, "deploy": release.cmd_deploy, "scale": release.cmd_scale, "upgrade": release.cmd_upgrade,
                "progress": report.cmd_progress, "cost": report.cmd_cost, "scope": setup.cmd_scope, "stage": project.cmd_stage, "validate": planning.cmd_validate,
                "wave": planning.cmd_wave, "gate": building.cmd_gate,
                "merge": building.cmd_merge, "resume": building.cmd_resume, "note": building.cmd_note}[args.cmd](root, p, args)
    except Stop as e:
        print(f"fw: {e}")
        return e.code


if __name__ == "__main__":
    sys.exit(main())
