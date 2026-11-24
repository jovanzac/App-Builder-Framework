"""Deploy, rollback, scale change and upgrade."""
import json
import shutil
import unittest

from test_fw import PY, REPO, Repo

DEPLOY = """import pathlib, shutil, sys
live, old = pathlib.Path('../live.txt'), pathlib.Path('../old.txt')
if sys.argv[1] == 'run':
    if live.exists():
        shutil.copy(live, old)
    shutil.copy('app.txt', live)
elif sys.argv[1] == 'rollback':
    shutil.copy(old, live)
else:
    print('checking', live.read_text())
    sys.exit(0 if 'good' in live.read_text() else 1)
"""


class Deploy(Repo):
    def setUp(self):
        super().setUp()
        self.project["gates"]["full"] = [f'{PY} -c "pass"']
        self.project["deploy"] = {k: f"{PY} deploy.py {k}" for k in ("run", "smoke", "rollback")}
        self.save()
        self.write("deploy.py", DEPLOY)
        self.write("app.txt", "good 1")
        self.commit()

    def live(self):
        return (self.tmp / "live.txt").read_text()

    def log(self):
        return (self.root / "docs/deploy-log.md").read_text(encoding="utf-8")

    def test_needs_a_yes_and_a_clean_green_base(self):
        self.assertIn("go-ahead", self.fw("deploy", code=2))
        self.write("dirt", "x")
        self.assertIn("uncommitted", self.fw("deploy", "--approved", code=2))
        (self.root / "dirt").unlink()
        self.project["gates"]["full"] = [f'{PY} -c "raise SystemExit(1)"']
        self.save()
        self.commit()
        self.assertIn("full gate failed", self.fw("deploy", "--approved", code=1))
        self.project["gates"]["full"] = []
        self.save()
        self.commit()
        self.assertIn("full gate missing", self.fw("deploy", "--approved", code=1))
        self.assertFalse((self.tmp / "live.txt").exists())

    def test_deploy_bad_release_and_rollback(self):
        self.fw("deploy", "--approved")
        self.assertEqual(self.live(), "good 1")
        self.write("app.txt", "bad 2")
        self.commit("chore: bad release")
        self.assertIn("SMOKE TEST FAILED", self.fw("deploy", "--approved", code=5))
        self.assertEqual(self.live(), "bad 2")
        self.assertIn("go-ahead", self.fw("deploy", "--rollback", code=2))
        self.fw("deploy", "--rollback", "--approved")
        self.assertEqual(self.live(), "good 1")
        results = [x.split(" · ")[-1] for x in self.log().splitlines() if x.startswith("- ")]
        self.assertEqual(results, ["live", "smoke test failed", "live"])
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_failed_deploy_command(self):
        self.project["deploy"]["run"] = f'{PY} -c "raise SystemExit(9)"'
        self.save()
        self.commit()
        self.assertIn("deploy command failed", self.fw("deploy", "--approved", code=1))
        self.assertIn("deploy command failed", self.log())

    def test_nothing_set(self):
        del self.project["deploy"]
        self.save()
        self.commit()
        self.assertIn("/app-ship", self.fw("deploy", "--approved", code=2))


class Scale(Repo):
    def setUp(self):
        super().setUp()
        for d in ("profiles", "traits"):
            shutil.copytree(REPO / "framework" / d, self.root / "framework" / d)
        self.project.update(tier="poc", traits=["payments"], lanes={"start": 1})
        self.save()
        self.commit()

    def test_shows_the_gap_then_applies(self):
        out = self.fw("scale", "personal")
        self.assertIn("+ One test or other evidence per criterion", out)
        self.assertIn("payments: Provider-hosted checkout", out)
        self.assertEqual(json.loads((self.root / "project.json").read_text())["tier"], "poc")
        self.fw("scale", "personal", "--apply")
        p = json.loads((self.root / "project.json").read_text())
        self.assertEqual((p["tier"], p["lanes"]["start"]), ("personal", 3))
        self.assertIn("Tier personal", (self.root / ".claude/rules/scope.md").read_text(encoding="utf-8"))
        self.assertIn("poc to personal", (self.root / "docs/decisions.md").read_text(encoding="utf-8"))

    def test_own_lane_count_is_kept(self):
        self.project["lanes"]["start"] = 6
        self.save()
        self.fw("scale", "standard", "--apply")
        self.assertEqual(json.loads((self.root / "project.json").read_text())["lanes"]["start"], 6)

    def test_same_or_unknown(self):
        self.fw("scale", "poc", code=2)
        self.fw("scale", "huge", code=2)


class Upgrade(Repo):
    def setUp(self):
        super().setUp()
        self.write("GUIDE.md", "v1")
        self.write("framework/traits/mine.md", "written here")
        self.write("framework/traits/ai.md", "v1")
        self.write("framework/profiles/poc.md", "v1")
        self.write("app.txt", "app")
        self.commit()
        self.git("branch", "framework")
        up = self.tmp / "up"
        self.git("clone", "-q", str(self.root), str(up))
        self.git("remote", "add", "framework", str(up))
        self.git("checkout", "-q", "-B", "main", cwd=up)
        for f in ("GUIDE.md", "framework/traits/ai.md", "framework/new.md", "app.txt"):
            self.write(f, "v2", up)
        (up / "framework/profiles/poc.md").unlink()
        self.commit("feat: v2", up)
        self.write("framework/traits/ai.md", "my change")
        self.commit("chore: own trait text")

    def read(self, f):
        return (self.root / f).read_text()

    def test_shows_then_applies_only_framework_files(self):
        out = self.fw("upgrade")
        for x in ("update GUIDE.md", "add    framework/new.md", "KEPT   framework/traits/ai.md", "gone upstream framework/profiles/poc.md"):
            self.assertIn(x, out)
        self.assertEqual(self.read("GUIDE.md"), "v1")
        self.fw("upgrade", "--apply")
        self.assertEqual((self.read("GUIDE.md"), self.read("framework/new.md")), ("v2", "v2"))
        self.assertEqual((self.read("framework/traits/ai.md"), self.read("app.txt")), ("my change", "app"))
        self.assertEqual((self.read("framework/traits/mine.md"), self.read("framework/profiles/poc.md")), ("written here", "v1"))
        self.commit("chore: upgrade framework")
        self.assertIn("up to date", self.fw("upgrade"))

    def test_refuses_dirty_tree_and_missing_remote(self):
        self.write("GUIDE.md", "unsaved")
        self.assertIn("uncommitted", self.fw("upgrade", "--apply", code=2))
        self.assertEqual(self.read("GUIDE.md"), "unsaved")
        self.git("remote", "remove", "framework")
        self.assertIn("remote", self.fw("upgrade", code=2))


if __name__ == "__main__":
    unittest.main()
