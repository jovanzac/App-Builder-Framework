"""End to end: every test runs the real fw against a throwaway git repo.

Run: python -m unittest discover -s framework/tests
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "framework"))
from fw import core  # noqa: E402

PY = f'"{sys.executable}"'
PLAN = """# Plan
## M0 Skeleton
exit: runs
### BG-1 Contracts
exit: ok
## M1 App
exit: try it
### BG-2 Catalogue
after: BG-1
exit: ok
### BG-3 Orders
after: BG-1
exit: ok
"""


def feature(fid, group="BG-2", status="planned", deps="", touches=None, extra="", body=None):
    body = body or "## Acceptance criteria\n- AC-1 [test] It works\n"
    module = fid.split("-")[0].lower()
    return (f"---\nid: {fid}\ntitle: Feature {fid}\nmodule: {module}\nstatus: {status}\ngroup: {group}\n"
            f"size: S   # small\ndeps: [{deps}]\ntouches: [{touches or module}]\n{extra}---\n## Goal\nx\n{body}")


class Repo(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fwtest")).resolve()
        self.addCleanup(self.wipe)
        cfg = self.tmp / "gitconfig"
        cfg.write_text("[user]\nname=t\nemail=t@example.invalid\n[init]\ndefaultBranch=main\n[core]\nautocrlf=false\n")
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": str(cfg), "GIT_CONFIG_NOSYSTEM": "1"}
        self.root = self.tmp / "app"
        self.root.mkdir()
        self.git("init", "-q")
        for name in ("fw", "fw.cmd", ".gitattributes", ".gitignore"):
            shutil.copy(REPO / name, self.root / name)
        shutil.copytree(REPO / ".githooks", self.root / ".githooks")
        for f in (self.root / ".githooks").iterdir():
            f.chmod(f.stat().st_mode | stat.S_IXUSR)
        shutil.copytree(REPO / "framework/fw", self.root / "framework/fw",
                        ignore=shutil.ignore_patterns("__pycache__"))
        self.project = {"name": "t", "tier": "personal", "stage": {"M1": "build"}, "base": "main",
                        "gates": {"quick": [f'{PY} -c "pass"'], "affected": [f'{PY} -c "pass"']}}
        self.save()
        self.write("docs/plan.md", PLAN)

    def wipe(self):
        def retry(fn, path, _):
            os.chmod(path, stat.S_IWRITE)
            fn(path)
        shutil.rmtree(self.tmp, onerror=retry)

    def save(self):
        self.write("project.json", json.dumps(self.project))

    def write(self, path, text, where=None):
        f = (where or self.root) / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8", newline="\n")

    def add(self, fid, where=None, **kw):
        self.write(f"docs/modules/{fid.split('-')[0].lower()}/features/{fid}-x.md", feature(fid, **kw), where)

    def run_(self, *cmd, cwd=None, stdin=None):
        return subprocess.run(cmd, cwd=cwd or self.root, env=self.env, capture_output=True,
                              encoding="utf-8", errors="replace", input=stdin)

    def git(self, *args, cwd=None, ok=True):
        r = self.run_("git", *args, cwd=cwd)
        if ok and r.returncode:
            self.fail(f"git {args}: {r.stdout}{r.stderr}")
        return r

    def fw(self, *args, code=0, cwd=None):
        r = self.run_(sys.executable, str(REPO / "framework/fw"), *args, cwd=cwd)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def commit(self, msg="chore: setup", where=None):
        self.git("add", "-A", cwd=where)
        self.git("commit", "-qm", msg, cwd=where)

    def hooks_on(self):
        self.git("config", "core.hooksPath", ".githooks")

    def lane(self, fid, files=None, status="done", test=True, group="BG-2"):
        tree = self.tmp / "lanes" / fid
        self.git("worktree", "add", "-q", "-b", f"feat/{fid}-x", str(tree))
        self.add(fid, where=tree, status=status, group=group)
        if test:
            slug = fid.lower().replace("-", "_")
            self.write(f"tests/test_{slug}.py", f"def test_{slug}_ac_1_works(): pass\n", tree)
        for path, text in (files or {}).items():
            self.write(path, text, tree)
        self.commit(f"feat: {fid}", tree)
        return tree


class Validate(Repo):
    def test_good_plan_and_group_rating(self):
        self.add("CAT-01")
        self.add("ORD-01", group="BG-3")
        out = self.fw("validate")
        self.assertIn("0 errors", out)
        self.assertIn("BG-2: 1 features, 1 can start together", out)

    def test_reports_each_kind_of_error(self):
        self.add("CAT-01", deps="CAT-02")
        self.add("CAT-02", deps="CAT-01, NOPE-1", group="BG-9")
        self.write("docs/modules/cat/features/CAT-01-copy.md", feature("CAT-01", body="none"))
        self.write("docs/brief.md", "## Success criteria\n- SC-1 a\n- SC-2 b\n")
        self.write("docs/plan.md", PLAN + "covers: SC-2\n")
        out = self.fw("validate", code=1)
        for text in ("circular dependency", "unknown dependency NOPE-1", "duplicate id CAT-01",
                     "'BG-9' is not in", "no acceptance criteria", "SC-1 is not covered"):
            self.assertIn(text, out)
        self.assertNotIn("SC-2 is not", out)

    def test_poc_brief_needs_no_features(self):
        self.project["tier"] = "poc"
        self.save()
        self.write("docs/brief.md", "- SC-1 a\n")
        self.fw("validate")

    def test_done_needs_evidence(self):
        self.add("CAT-01", status="done")
        self.assertIn("without evidence for AC-1", self.fw("validate", code=1))
        self.write("tests/test_a.py", "def test_cat_01_ac_10_other(): pass\n")
        self.assertIn("without evidence for AC-1", self.fw("validate", code=1))
        self.write("framework/tests/t.py", "def test_cat_01_ac_1(): pass")
        self.assertIn("without evidence", self.fw("validate", code=1))
        self.write("tests/a.test.ts", "it('CAT-01 AC-1 works')\n")
        self.fw("validate")

    def test_measure_evidence_is_a_line_in_the_file(self):
        body = "- AC-1 [measure] fast\n## Evidence\n"
        self.add("CAT-01", status="done", body=body)
        self.fw("validate", code=1)
        self.add("CAT-01", status="done", body=body + "- AC-1: 120 ms\n")
        self.fw("validate")

    def test_slow_group_is_pointed_out(self):
        for i in (1, 2, 3):
            self.add(f"CAT-0{i}")
        self.assertIn("SLOW: same places touched", self.fw("validate"))


class Wave(Repo):
    def wave(self, *args):
        return json.loads(self.fw("wave", "--json", *args))

    def ids(self, w):
        return [x["id"] for x in w["start"]]

    def test_ready_order_and_collisions(self):
        self.add("AUTH-01", group="BG-1", status="done")
        self.add("CAT-01", deps="AUTH-01")
        self.add("CAT-02", deps="AUTH-01")                       # collides with CAT-01
        self.add("ORD-01", group="BG-3", deps="AUTH-01")
        self.add("ORD-02", group="BG-3", deps="ORD-01")          # makes ORD-01 the longest chain
        self.add("ADM-01", group="BG-3", deps="MISSING-1")
        self.commit()
        w = self.wave()
        self.assertEqual(self.ids(w), ["ORD-01", "CAT-01"])
        self.assertEqual(w["couldRun"], 2)
        self.assertEqual(self.ids(self.wave("--allow-overlap")), ["ORD-01", "CAT-01", "CAT-02"])
        self.assertEqual(self.ids(self.wave("BG-2")), ["CAT-01"])
        self.assertEqual(self.ids(self.wave("--lanes", "1")), ["ORD-01"])
        self.fw("wave", "BG-77", code=2)

    def test_reads_base_not_working_tree(self):
        self.add("AUTH-01", group="BG-1")
        self.add("CAT-01", deps="AUTH-01")
        self.commit()
        self.add("AUTH-01", group="BG-1", status="done")         # not committed
        self.assertEqual(self.ids(self.wave()), ["AUTH-01"])

    def test_lane_states(self):
        for fid in ("AAA-01", "BBB-01", "CCC-01", "DDD-01"):
            self.add(fid)
        self.commit()
        self.git("branch", "feat/AAA-01-x")                      # exited with no commits
        log = self.root / ".git/logs/refs/heads/feat/AAA-01-x"
        os.utime(log, (log.stat().st_mtime - 7200,) * 2)
        self.lane("BBB-01", status="in-progress")
        self.lane("CCC-01")
        w = self.wave()
        self.assertEqual([(x["id"], x["why"]) for x in w["stalled"]], [("AAA-01", "no commits")])
        self.assertEqual((w["running"], w["finished"]), (["BBB-01"], ["CCC-01"]))
        self.assertEqual(self.ids(w), ["DDD-01"])

    def test_lane_that_just_started_is_not_stalled(self):
        self.add("AAA-01")
        self.commit()
        self.git("worktree", "add", "-q", "-b", "feat/AAA-01-x", str(self.tmp / "lane"))
        w = self.wave()
        self.assertEqual((w["stalled"], w["running"], self.ids(w)), ([], ["AAA-01"], []))

    def test_lane_claims_only_what_it_changed(self):
        self.add("CAT-01", status="in-progress")
        self.add("ORD-01")
        self.commit()
        self.lane("ORD-01", status="in-progress")
        self.add("CAT-01")                                       # base moves on
        self.commit()
        self.assertEqual(self.ids(self.wave()), ["CAT-01"])

    def test_old_lane_is_stalled(self):
        self.project["lanes"] = {"staleMinutes": -1}
        self.save()
        self.add("AAA-01")
        self.commit()
        self.lane("AAA-01", status="in-progress")
        self.assertIn("min ago", self.wave()["stalled"][0]["why"])

    def test_models_and_lane_suggestion(self):
        self.add("AAA-01", extra="care: [novel]\n")
        self.add("BBB-01")
        self.add("CCC-01", group="BG-1")                         # M0
        self.commit()
        w = self.wave()
        self.assertEqual({x["id"]: x["model"] for x in w["start"]},
                         {"AAA-01": "opus", "BBB-01": "sonnet", "CCC-01": "opus"})
        self.write(".fw/merges.jsonl", '{"id": "BBB-01", "result": "gate"}\n' * 2)
        w = self.wave()
        self.assertEqual({x["id"]: x["model"] for x in w["start"]}["BBB-01"], "opus")
        self.write(".fw/merges.jsonl", '{"id": "Z-1", "result": "merged"}\n' * 5)
        self.assertEqual(self.wave()["suggested"], 4)
        self.write(".fw/merges.jsonl", '{"id": "Z-1", "result": "conflict"}\n')
        self.assertEqual(self.wave()["suggested"], 2)


class Gate(Repo):
    def gate(self, steps, code, level="quick"):
        self.project["gates"] = {level: steps}
        self.save()
        self.commit()
        return self.fw("gate", level, code=code)

    def test_pass_and_missing(self):
        self.assertIn("gate quick: passed", self.gate([f'{PY} -c "pass"'], 0))
        self.assertIn("MISSING", self.fw("gate", "full", code=3))

    def test_failure_is_short_and_logged_in_utf8(self):
        self.write("t.py", "for i in range(500): print('noise', i)\nprint('FAILED test_é'); raise SystemExit(1)\n")
        out = self.gate([{"name": "unit", "run": f"{PY} t.py"}], 1)
        self.assertIn("FAIL unit", out)
        self.assertIn("FAILED test_é", out)
        self.assertLess(len(out.splitlines()), 15)
        log = (self.root / ".fw/logs/quick-1.log").read_text(encoding="utf-8")
        self.assertEqual(log.count("noise"), 500)

    def test_modules_and_dependents(self):
        self.project.update(modules={"auth": ["src/auth/**"], "web": ["src/web/**"]},
                            moduleDeps={"web": ["auth"]})
        step = [f"{PY} -c \"print('MODS {{modules}}')\""]
        self.project["gates"] = {"quick": step, "affected": step}
        self.save()
        self.commit()
        self.git("checkout", "-qb", "feat/AUTH-01-x")
        self.assertIn("no module touched", self.fw("gate", "quick"))
        self.write("src/auth/a/b.py", "x")
        self.fw("gate", "quick")
        self.assertIn("MODS auth\n", (self.root / ".fw/logs/quick-1.log").read_text())
        self.fw("gate", "affected")
        self.assertIn("MODS auth web", (self.root / ".fw/logs/affected-1.log").read_text())


class Merge(Repo):
    """The F1 exit: two build groups, three lanes, a decisions overlap, one refused conflict."""

    def test_fake_project(self):
        for fid, group in (("CAT-01", "BG-2"), ("CAT-02", "BG-2"), ("ORD-01", "BG-3")):
            self.add(fid, group=group)
        self.write("docs/decisions.md", "# Decisions\n")
        self.write("src/shared.txt", "one\n")
        self.hooks_on()
        self.commit()
        self.lane("CAT-01", {"docs/decisions.md": "# Decisions\n\n## CAT-01 chose A\n", "src/shared.txt": "cat\n"})
        self.lane("CAT-02", {"src/shared.txt": "clash\n"})
        self.lane("ORD-01", {"docs/decisions.md": "# Decisions\n\n## ORD-01 chose B\n"}, group="BG-3")
        out = self.fw("merge", code=3)
        self.assertIn("2 merged, 1 not merged", out)
        self.assertIn("NOT MERGED (conflict): needs a decision: src/shared.txt", out)
        log = (self.root / "docs/decisions.md").read_text(encoding="utf-8")
        self.assertIn("CAT-01 chose A", log)
        self.assertIn("ORD-01 chose B", log)
        self.assertEqual((self.root / "src/shared.txt").read_text(), "cat\n")
        branches = self.git("branch", "--format=%(refname:short)").stdout.split()
        self.assertEqual(branches, ["feat/CAT-02-x", "main"])
        self.assertTrue((self.tmp / "lanes/CAT-02").exists())
        self.assertFalse((self.tmp / "lanes/CAT-01").exists())
        # the refused lane is left exactly as it was
        tree = self.tmp / "lanes/CAT-02"
        self.assertEqual(self.git("status", "--porcelain", cwd=tree).stdout, "")
        self.assertEqual((tree / "src/shared.txt").read_text(), "clash\n")
        status = {f.id: f.status for f in core.features_in_tree(self.root)}
        self.assertEqual(status, {"CAT-01": "done", "CAT-02": "planned", "ORD-01": "done"})
        # once someone settles it, the lane merges
        self.git("merge", "main", cwd=tree, ok=False)
        self.write("src/shared.txt", "cat and clash\n", tree)
        self.commit("merge: main into lane", tree)
        self.fw("merge")
        self.assertEqual((self.root / "src/shared.txt").read_text(), "cat and clash\n")

    def test_refuses_without_evidence_unless_waived(self):
        self.add("CAT-01")
        self.commit()
        self.lane("CAT-01", test=False)
        self.assertIn("NOT MERGED (evidence)", self.fw("merge", code=3))
        self.fw("merge", "--waive", "demo only", code=2)         # must name the feature
        self.fw("merge", "CAT-01", "--waive", "demo only")
        self.assertIn("demo only", (self.root / "docs/decisions.md").read_text(encoding="utf-8"))

    def test_judge_never_holds_a_lane(self):
        self.add("CAT-01")
        self.commit()
        tree = self.lane("CAT-01")
        self.write("docs/modules/cat/features/CAT-01-x.md", feature(
            "CAT-01", status="done", body="- AC-1 [test] x\n- AC-2 [judge] calm\n"), tree)
        self.commit("docs: judge", tree)
        self.assertIn("says nothing about AC-2 [judge]", self.fw("merge"))
        self.assertIn("note  CAT-01: done without evidence for AC-2 [judge]", self.fw("validate"))

    def test_quoted_titles(self):
        for raw, want in (('"My chores" view', '"My chores" view'), ('"All of it"', "All of it")):
            self.assertEqual(core.parse_feature("p", f"---\nid: A-1\ntitle: {raw}\n---\n").title, want)

    def test_refuses_failing_or_missing_gate(self):
        self.project["gates"] = {"quick": [f'{PY} -c "raise SystemExit(1)"']}
        self.save()
        self.add("CAT-01")
        self.commit()
        self.lane("CAT-01")
        self.assertIn("NOT MERGED (gate)", self.fw("merge", code=3))
        self.project["gates"] = {}
        self.save()
        self.commit()
        self.assertIn("no quick gate", self.fw("merge", code=3))
        self.assertIn("feat/CAT-01-x", self.git("branch").stdout)

    def test_refuses_unfinished_dirty_and_wrong_place(self):
        self.add("CAT-01")
        self.add("ORD-01")
        self.commit()
        self.lane("CAT-01", status="in-progress")
        tree = self.lane("ORD-01")
        self.write("stray.txt", "x", tree)
        self.assertIn("still in progress", self.fw("merge", "CAT-01", code=3))
        self.assertIn("uncommitted", self.fw("merge", "ORD-01", code=3))
        self.assertTrue((tree / "stray.txt").exists())
        self.write("dirt.txt", "x")                              # untracked: no reason to stop
        self.fw("merge", "CAT-01", code=3)
        self.write("docs/plan.md", "changed")
        self.assertIn("uncommitted changes", self.fw("merge", code=2))
        self.git("checkout", "-q", "docs/plan.md")
        self.git("checkout", "-qb", "other")
        self.assertIn("must be on main", self.fw("merge", code=2))

    def test_production_needs_approval(self):
        self.project["tier"] = "production"
        self.save()
        self.add("CAT-01")
        self.commit()
        self.lane("CAT-01")
        self.fw("merge", code=2)
        self.fw("merge", "--approved")

    def test_generated_file_is_rebuilt_from_both_sides(self):
        self.write("gen.py", "import pathlib\npathlib.Path('gen.txt').write_text(''.join(sorted(p.name + chr(10) for p in pathlib.Path('src').iterdir())))\n")
        self.write("src/base.txt", "x")
        self.write("gen.txt", "base.txt\n")
        self.project["hotspots"] = [{"glob": "gen.txt", "do": "regenerate", "run": f"{PY} gen.py"}]
        self.save()
        self.add("CAT-01")
        self.add("ORD-01")
        self.commit()
        self.lane("CAT-01", {"src/a.txt": "x", "gen.txt": "a.txt\nbase.txt\n"})
        self.lane("ORD-01", {"src/o.txt": "x", "gen.txt": "base.txt\no.txt\n"})
        self.assertIn("2 merged", self.fw("merge"))
        self.assertEqual((self.root / "gen.txt").read_text().split(), ["a.txt", "base.txt", "o.txt"])

    def test_two_hotspots_both_rebuilt(self):
        gen = ("import pathlib, sys\nnames = sorted(p.name for p in pathlib.Path('src').iterdir())\n"
               "pathlib.Path(sys.argv[1]).write_text(' '.join(names))\n")
        self.write("gen.py", gen)
        self.write("src/base.txt", "x")
        self.project["hotspots"] = [{"glob": f, "do": "regenerate", "run": f"{PY} gen.py {f}"}
                                    for f in ("one.txt", "two.txt")]
        for f in ("one.txt", "two.txt"):
            self.write(f, "base.txt")
        self.save()
        self.add("CAT-01")
        self.add("ORD-01")
        self.commit()
        self.lane("CAT-01", {"src/a.txt": "x", "one.txt": "a.txt base.txt", "two.txt": "a.txt base.txt"})
        self.lane("ORD-01", {"src/o.txt": "x", "one.txt": "base.txt o.txt", "two.txt": "base.txt o.txt"})
        self.assertIn("2 merged", self.fw("merge"))
        for f in ("one.txt", "two.txt"):
            self.assertEqual((self.root / f).read_text(), "a.txt base.txt o.txt")

    def test_failed_rebuild_leaves_the_lane_alone(self):
        self.write("gen.txt", "base")
        self.project["hotspots"] = [{"glob": "gen.txt", "do": "regenerate", "run": f'{PY} -c "raise SystemExit(1)"'}]
        self.save()
        self.add("CAT-01")
        self.add("ORD-01")
        self.commit()
        self.lane("CAT-01", {"gen.txt": "a"})
        tree = self.lane("ORD-01", {"gen.txt": "o"})
        self.assertIn("hotspot command failed", self.fw("merge", code=3))
        self.assertEqual(self.git("status", "--porcelain", cwd=tree).stdout, "")
        self.assertEqual((tree / "gen.txt").read_text(), "o")

    def test_red_base_is_reported(self):
        # passes inside a lane worktree, fails in the main checkout
        self.project["gates"]["affected"] = [f"{PY} -c \"import os; raise SystemExit(os.path.isdir('.git'))\""]
        self.save()
        self.add("CAT-01")
        self.commit()
        self.lane("CAT-01")
        self.assertIn("IS RED", self.fw("merge", code=4))

    def test_agent_worktree_branch_is_cleaned_up(self):
        self.add("CAT-01")
        self.commit()
        tree = self.tmp / "agent-1"
        self.git("worktree", "add", "-q", "-b", "worktree-agent-1", str(tree))
        self.git("checkout", "-qb", "feat/CAT-01-x", cwd=tree)
        self.add("CAT-01", where=tree, status="done")
        self.write("tests/t.py", "def test_cat_01_ac_1(): pass\n", tree)
        self.commit("feat: x", tree)
        self.fw("merge")
        self.assertEqual(self.git("branch", "--format=%(refname:short)").stdout.split(), ["main"])


class Stage(Repo):
    def test_advance_needs_outputs_and_approval(self):
        self.project["stage"] = {"M0": "start"}
        self.save()
        self.commit()
        self.assertIn("docs/brief.md", self.fw("stage", "--advance", "--approved", code=1))
        self.write("docs/brief.md", "x")
        self.write(".claude/rules/scope.md", "x")
        self.assertIn("user's OK", self.fw("stage", "--advance", code=1))
        self.assertIn("start -> design", self.fw("stage", "--advance", "--approved"))

    def test_skip_is_logged(self):
        self.project["stage"] = {"M0": "start"}
        self.save()
        self.fw("stage", "--advance", "--skip", "just trying")
        self.assertIn("just trying", (self.root / "docs/decisions.md").read_text(encoding="utf-8"))

    def test_later_milestone_begins_at_plan(self):
        self.add("CAT-01")
        self.project["stage"] = {"M0": "build"}
        self.save()
        self.assertIn("plan -> build", self.fw("stage", "M1", "--advance", "--approved"))

    def test_stages_are_per_milestone(self):
        self.project["stage"] = {"M0": "check", "M1": "plan"}
        self.save()
        self.add("CAT-01")
        self.fw("stage", "M1", "--advance", "--approved")
        stage = json.loads((self.root / "project.json").read_text(encoding="utf-8"))["stage"]
        self.assertEqual(stage, {"M0": "check", "M1": "build"})


class Init(Repo):
    def setUp(self):
        super().setUp()
        (self.root / "project.json").unlink()
        shutil.rmtree(self.root / "docs")
        for d in ("profiles", "traits", "templates"):
            shutil.copytree(REPO / "framework" / d, self.root / "framework" / d)
        self.write("PLAN.md", "framework plan")
        self.commit()

    def init(self, *args, code=0):
        return self.fw("init", "--name", "my-app", *args, code=code)

    def test_fresh_history_keeps_the_framework(self):
        self.git("remote", "add", "origin", "https://example.invalid/fw.git")
        self.init("--tier", "personal", "--traits", "accounts", "--signature", "instant", "--fresh", "--settings")
        self.assertEqual(self.git("rev-list", "--count", "main").stdout.strip(), "1")
        self.assertEqual(self.git("show", "framework:PLAN.md").stdout, "framework plan")
        self.assertFalse((self.root / "PLAN.md").exists())
        self.assertEqual(self.git("remote").stdout.strip(), "framework")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")
        scope = (self.root / ".claude/rules/scope.md").read_text(encoding="utf-8")
        for text in ("Tier personal", "Trait accounts", "deny by default", "instant"):
            self.assertIn(text, scope)
        self.assertNotIn("pretend users", scope)
        self.assertTrue((self.root / ".claude/settings.json").exists())
        self.init("--tier", "poc", code=2)

    def test_ecc_is_always_off_and_settings_are_a_choice(self):
        f = self.root / ".claude/settings.json"
        self.init("--tier", "poc")
        self.assertEqual(json.loads(f.read_text(encoding="utf-8")), {"enabledPlugins": {"ecc@ecc": False}})
        self.assertIn("note claude settings installed", self.fw("doctor"))
        (self.root / "project.json").unlink()
        self.init("--tier", "poc", "--settings")   # settings later still go in, ECC stays off
        s = json.loads(f.read_text(encoding="utf-8"))
        self.assertIn("stage_gate", json.dumps(s))
        self.assertIs(s["enabledPlugins"]["ecc@ecc"], False)

    def test_poc_gets_only_the_guard(self):
        self.init("--tier", "poc", "--traits", "payments")
        scope = (self.root / ".claude/rules/scope.md").read_text(encoding="utf-8")
        self.assertIn("test mode only", scope)
        self.assertNotIn("reconciliation", scope)
        self.assertNotIn("stage_gate", (self.root / ".claude/settings.json").read_text(encoding="utf-8"))

    def test_refuses_unknown_trait_and_dirty_tree(self):
        self.assertIn("telepathy", self.init("--tier", "poc", "--traits", "telepathy", code=2))
        self.write("dirt", "x")
        self.init("--tier", "poc", "--fresh", code=2)
        self.assertFalse((self.root / "project.json").exists())

    def test_every_tier_and_trait_compiles(self):
        self.init("--tier", "poc", "--traits", ",".join(p.stem for p in (REPO / "framework/traits").glob("*.md")))
        for tier in core.TIERS:
            p = json.loads((self.root / "project.json").read_text(encoding="utf-8"))
            self.write("project.json", json.dumps({**p, "tier": tier}))
            self.fw("scope")
            self.assertLess(len((self.root / ".claude/rules/scope.md").read_text(encoding="utf-8")), 4000)


class Skills(unittest.TestCase):
    def test_same_form_and_real_commands(self):
        for f in (REPO / ".claude/skills").glob("app-*/SKILL.md"):
            text = f.read_text(encoding="utf-8")
            for part in ("disable-model-invocation: true", "## Inputs", "Finds by itself", "**Needed:**",
                         "**Helpful:**", "## Ends with", f"name: {f.parent.name}", "typed after the command"):
                self.assertIn(part, text, f)

    def test_recipes_hold_valid_gates(self):
        import re
        for f in (REPO / "framework/stacks").glob("*.md"):
            block = re.search(r"```json\n(.*?)```", f.read_text(encoding="utf-8"), re.S)
            self.assertEqual(set(json.loads(block[1])), {"quick", "affected", "full"}, f)


class GitHooks(Repo):
    def setUp(self):
        super().setUp()
        self.write("docs/decisions.md", "# Decisions\nold\n")
        self.commit()
        self.hooks_on()

    def try_commit(self, msg, path="docs/a.md", text="x"):
        self.write(path, text)
        self.git("add", "-A", "-f")
        return self.git("commit", "-qm", msg, ok=False)

    def allowed(self, *a, **k):
        r = self.try_commit(*a, **k)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def blocked(self, why, *a, **k):
        r = self.try_commit(*a, **k)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(why, r.stdout + r.stderr)
        self.git("reset", "-q", "--hard")

    def test_decisions_only_gain_lines(self):
        self.allowed("docs: more", path="docs/decisions.md", text="# Decisions\nold\nnew\n")
        self.blocked("only gain lines", "docs: rewrite", path="docs/decisions.md", text="# Decisions\n")

    def test_secrets(self):
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        r = self.try_commit("docs: x", text=f"key {key}")
        self.assertIn("AWS key", r.stdout + r.stderr)
        self.assertNotIn(key, r.stdout + r.stderr)
        self.git("reset", "-q", "--hard")
        self.blocked("secret file", "chore: x", path=".env", text="A=1")
        self.allowed("chore: x", path=".env.example", text="A=")

    def test_utf8_docs(self):
        self.allowed("docs: café", text="café")
        (self.root / "docs/a.md").write_bytes("café".encode("latin-1"))
        self.git("add", "-A")
        r = self.git("commit", "-qm", "docs: x", ok=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not UTF-8", r.stdout + r.stderr)

    def test_message_and_base_rule(self):
        self.allowed("docs: fine")
        self.blocked("message should start", "did things", text="y")
        self.blocked("only docs and chore", "feat: on base", text="z")
        self.git("checkout", "-qb", "feat/X-1")
        self.allowed("feat: on a branch", text="z")

    def test_explore_is_free_except_secrets(self):
        self.git("checkout", "-qb", "explore/idea")
        self.allowed("whatever", path="docs/decisions.md", text="gone\n")
        self.blocked("secret file", "whatever", path=".env", text="A=1")


class StageHook(Repo):
    def hook(self, path, branch=None):
        data = {"tool_input": {"file_path": str(self.root / path)}, "cwd": str(self.root)}
        r = self.run_(sys.executable, str(REPO / ".claude/hooks/stage_gate.py"), stdin=json.dumps(data))
        return r.returncode

    def test_blocks_app_code_until_building(self):
        self.project["stage"] = {"M0": "plan"}
        self.save()
        self.assertEqual(self.hook("src/app.py"), 2)
        self.assertEqual(self.hook("docs/plan.md"), 0)
        self.git("checkout", "-qb", "explore/x")
        self.assertEqual(self.hook("src/app.py"), 0)
        self.git("checkout", "-qb", "other")
        self.fw("stage", "--unlock")
        self.assertEqual(self.hook("src/app.py"), 0)
        self.fw("stage", "--lock")
        self.assertEqual(self.hook("src/app.py"), 2)
        self.project["stage"] = {"M0": "build"}
        self.save()
        self.assertEqual(self.hook("src/app.py"), 0)

    def test_broken_input_never_blocks(self):
        r = self.run_(sys.executable, str(REPO / ".claude/hooks/stage_gate.py"), stdin="not json")
        self.assertEqual(r.returncode, 0)


class Setup(Repo):
    FW = "git@github.com:someone/framework.git"

    def setUp(self):
        super().setUp()
        self.write("CLAUDE.md", "# App framework (the framework itself)\n")
        self.commit()
        self.git("remote", "add", "origin", self.FW)

    def remotes(self):
        return self.git("remote", "-v").stdout

    def test_new_remote_and_framework_fenced(self):
        out = self.fw("setup", "--remote", "https://example.invalid/my-app.git")
        self.assertIn("origin:    https://example.invalid/my-app.git", out)
        self.assertEqual(self.git("remote", "get-url", "framework").stdout.strip(), self.FW)
        push = self.git("push", "framework", "main", ok=False)
        self.assertNotEqual(push.returncode, 0)
        self.assertEqual(self.git("config", "core.hooksPath").stdout.strip(), ".githooks")
        # init --fresh afterwards keeps both as they are
        shutil.copytree(REPO / "framework/profiles", self.root / "framework/profiles")
        shutil.copytree(REPO / "framework/templates", self.root / "framework/templates")
        (self.root / "project.json").unlink()
        self.commit()
        self.fw("init", "--name", "a", "--tier", "poc", "--fresh")
        self.assertEqual(self.git("remote", "get-url", "origin").stdout.strip(), "https://example.invalid/my-app.git")
        self.assertEqual(self.git("remote", "get-url", "--push", "framework").stdout.strip(), "no-push-framework-is-fetch-only")

    def test_no_remote_leaves_no_origin(self):
        self.assertIn("origin:    none", self.fw("setup", "--settings"))
        self.assertNotIn("origin", self.remotes())
        self.assertTrue((self.root / ".claude/settings.json").exists())
        self.fw("setup")   # twice is harmless
        self.assertNotIn("origin", self.remotes())

    def test_refuses_the_framework_address(self):
        self.fw("setup", "--remote", "https://github.com/someone/framework", code=2)
        self.assertEqual(self.git("remote").stdout.split(), ["origin"])

    def test_existing_repo_keeps_its_origin(self):
        self.write("CLAUDE.md", "# My own app\n")
        self.commit()
        self.fw("setup")
        self.assertEqual(self.git("remote").stdout.split(), ["origin"])


class Doctor(Repo):
    def test_reports_and_fixes(self):
        self.commit()
        self.assertIn("FAIL git hooks on", self.fw("doctor", code=1))
        self.assertIn("ok   git hooks on", self.fw("doctor", "--fix"))

    def test_launcher(self):
        self.commit()
        cmd = ["cmd", "/c", str(self.root / "fw.cmd")] if os.name == "nt" else ["sh", str(self.root / "fw")]
        self.assertIn("M1: build", self.run_(*cmd, "stage", "M1").stdout)


class Templates(Repo):
    def test_templates_pass_validate(self):
        src = REPO / "framework/templates"
        self.write("docs/plan.md", (src / "plan.md").read_text(encoding="utf-8"))
        self.write("docs/modules/mod/features/MOD-01-x.md", (src / "feature.md").read_text(encoding="utf-8"))
        shutil.copy(src / "project.json", self.root / "project.json")
        self.assertIn("0 errors", self.fw("validate"))
        json.loads((src / "settings.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
