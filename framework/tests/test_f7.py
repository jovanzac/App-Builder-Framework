"""F7: guides, routing, lessons, and the watch list at merge."""
import json
import re
import shutil
import unittest

from test_fw import REPO, Repo
from fw import lens

GUIDES = REPO / "framework/guides"


class Form(unittest.TestCase):
    used = "".join(f.read_text(encoding="utf-8") for f in (REPO / ".claude").rglob("*.md"))

    def test_short_and_in_use(self):
        routed = {g for g, _ in lens.TOPICS} | {"tests-errors"}
        for f in GUIDES.glob("*.md"):
            self.assertLess(f.stat().st_size, 4000, f)
            self.assertTrue(f.stem in routed or f"`{f.stem}`" in self.used or f"guides/{f.stem}.md" in self.used, f.stem)

    def test_every_pack_has_its_parts_and_a_route(self):
        routed = {name for _, name in lens.LANGS}
        for f in (GUIDES / "lang").glob("*.md"):
            self.assertIn(f.stem, routed)
            text = f.read_text(encoding="utf-8")
            self.assertLess(len(text), 4000, f)
            self.assertIn("**Check:**", text, f)
        for name in routed:
            self.assertTrue((GUIDES / f"lang/{name}.md").exists(), name)

    def test_routes_point_at_real_guides(self):
        for g, _ in lens.TOPICS:
            self.assertTrue((GUIDES / f"{g}.md").exists(), g)
            self.assertIn(g, lens.LENS_OF)

    def test_plan_rows_are_real(self):
        text = (REPO / "F7-PLAN.md").read_text(encoding="utf-8")
        for g in re.findall(r"\*\*`(\w+)` guide\*\*", text):
            self.assertTrue((GUIDES / f"{g}.md").exists(), g)
        for tr in ("regulated", "offline", "realtime"):
            self.assertTrue((REPO / f"framework/traits/{tr}.md").exists())


class Routing(unittest.TestCase):
    def route(self, text, *files, traits=()):
        return lens.pick(text, files, traits)

    def test_picks_the_specialist(self):
        for text, want in (("Sign in with a password and keep a session", "security"),
                           ("Bookings stored in sqlite, many processes at once", "data"),
                           ("A calm screen with one big button, works by keyboard", "interface"),
                           ("Answer questions with RAG over documents, prompt versions", "ai"),
                           ("Scan 100k files fast with flat memory", "performance"),
                           ("Public HTTP API with an OpenAPI contract", "boundaries"),
                           ("Train a classifier on the dataset, accuracy over 0.9", "ml"),
                           ("Refactor the legacy importer", "change"),
                           ("Deploy with rollback and monitoring", "release")):
            guides, _, _ = self.route(text)
            self.assertIn(want, guides, text)
            self.assertLessEqual(len(guides), 4)
            self.assertEqual(guides[0], "tests-errors")

    def test_languages_by_file(self):
        self.assertEqual(self.route("x", "a/b.py")[1], ["python"])
        self.assertEqual(self.route("x", "a.tsx")[1], ["react", "typescript"])
        self.assertIn("sql", self.route("x", "db/migrations/1.sql")[1])
        self.assertEqual(self.route("x", "Dockerfile")[1], ["docker"])
        self.assertLessEqual(len(self.route("x", "a.py", "b.go", "c.rs", "d.java")[1]), 3)

    def test_traits_add_security(self):
        self.assertIn("security", self.route("A page with a list", traits=["accounts"])[0])
        self.assertNotIn("security", self.route("Add two numbers", traits=["accounts"])[0])

    def test_plain_work_stays_light(self):
        self.assertEqual(self.route("Add two numbers", "m.go"), (["tests-errors"], ["go"], []))


class Lens(Repo):
    def setUp(self):
        super().setUp()
        shutil.copytree(GUIDES, self.root / "framework/guides")
        self.project["modules"] = {"cat": ["src/cat/**"]}
        self.save()
        self.write("src/cat/a.py", "x = 1\n")
        self.write("web/b.tsx", "x\n")
        self.add("CAT-01", body="## Acceptance criteria\n- AC-1 [test] Sign in with a password\n")
        self.commit()

    def test_by_feature(self):
        out = self.fw("lens", "CAT-01")
        for x in ("# Tests and errors", "# Security", "# Python", "review lenses: security"):
            self.assertIn(x, out)
        self.assertNotIn("# React", out)
        self.assertLess(len(out), 16000)
        self.assertIn("guides/security.md", self.fw("lens", "CAT-01", "--names"))
        self.fw("lens", "NOPE-1", code=2)

    def test_by_branch(self):
        self.git("checkout", "-qb", "other")
        self.write("src/cat/q.sql", "CREATE TABLE t (id int); -- transaction lock\n")
        self.commit("feat: x")
        out = self.fw("lens", "--names")
        self.assertIn("guides/lang/sql.md", out)
        self.assertIn("guides/data.md", out)
        self.assertNotIn("python", out)

    def test_by_files_and_kind(self):
        out = self.fw("lens", "--files", "src/cat", "--kind", "bug", "--names")
        self.assertIn("guides/debugging.md", out)
        self.assertIn("guides/lang/python.md", out)
        self.assertIn("guides/change.md", self.fw("lens", "--files", "web/b.tsx", "--kind", "change", "--names"))

    def test_wave_names_guides_and_reviewers(self):
        self.add("CAT-01", extra="care: [critical]\n", body="## Acceptance criteria\n- AC-1 [test] Sign in\n")
        self.commit()
        start = json.loads(self.fw("wave", "--json"))["start"][0]
        self.assertIn("framework/guides/security.md", start["guides"])
        self.assertIn("framework/guides/lang/python.md", start["guides"])
        self.assertEqual((start["review"], start["reviewers"]), (True, 2))

    def test_lessons(self):
        self.fw("lesson", "Close the cursor before the next write, sqlite locks")
        self.assertIn("already there", self.fw("lesson", "close the cursor before the next write, sqlite locks"))
        self.fw("lesson", "Second one")
        lines = [x for x in (self.root / "docs/lessons.md").read_text(encoding="utf-8").splitlines() if x.startswith("- ")]
        self.assertEqual(len(lines), 2)
        self.assertIn("Second one", self.fw("lens", "CAT-01"))


class Watch(Repo):
    def setUp(self):
        super().setUp()
        self.add("CAT-01")
        self.write("tests/test_old.py", "def test_old_one(): pass\n\n\ndef test_old_two(): pass\n")
        self.write("pyproject.toml", "[tool.ruff]\nline-length = 100\n")
        self.commit()

    def refused(self, files, why):
        tree = self.lane("CAT-01", files)
        out = self.fw("merge", code=3)
        self.assertIn("NOT MERGED (watch)", out)
        self.assertIn(why, out)
        return tree

    def test_skipped_test(self):
        self.refused({"tests/test_new.py": "import unittest\n\n\n@unittest.skip('later')\ndef test_new(): pass\n"}, "test skipped")

    def test_only(self):
        self.refused({"web/a.test.ts": "it.only('works', () => {})\n"}, "test skipped")

    def test_removed_test_and_accept(self):
        self.refused({"tests/test_old.py": "def test_old_one(): pass\n"}, "test removed or renamed: test_old_two")
        self.fw("merge", "--accept", "x", code=2)
        self.fw("merge", "CAT-01", "--accept", "covered by test_old_one")
        log = (self.root / "docs/decisions.md").read_text(encoding="utf-8")
        self.assertIn("covered by test_old_one", log)
        self.assertIn("test_old_two", log)

    def test_deleted_test_file(self):
        tree = self.lane("CAT-01")
        (tree / "tests/test_old.py").unlink()
        self.commit("chore: gone", tree)
        self.assertIn("test file deleted", self.fw("merge", code=3))

    def test_fewer_gates(self):
        p = {**self.project, "gates": {**self.project["gates"], "affected": []}}
        self.refused({"project.json": json.dumps(p)}, "fewer steps")

    def test_moved_test_is_fine(self):
        tree = self.lane("CAT-01")
        (tree / "tests/test_old.py").rename(tree / "tests/test_moved.py")
        self.commit("chore: move", tree)
        self.assertIn("1 merged", self.fw("merge"))

    def test_softer_things_are_shown_only(self):
        self.lane("CAT-01", {"src/a.py": "import os  # noqa\n\n# TODO later\n", "pyproject.toml": "[tool.ruff]\nignore = ['E501']\n"})
        out = self.fw("merge")
        for x in ("check silenced: src/a.py", "left behind: src/a.py", "check settings changed: pyproject.toml", "may loosen a check", "1 merged"):
            self.assertIn(x, out)

    def test_clean_lane_is_quiet(self):
        self.lane("CAT-01", {"src/a.py": "x = 1\n"})
        self.assertNotIn("look:", self.fw("merge"))


if __name__ == "__main__":
    unittest.main()
