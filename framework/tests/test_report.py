"""Progress page, cost report and guide."""
import json
import re
import shutil
import subprocess
import sys
import unittest
import urllib.error
import urllib.request

from test_fw import REPO, Repo


class Progress(Repo):
    def setUp(self):
        super().setUp()
        self.add("AUTH-01", group="BG-1", status="done", body="- AC-1 [judge] calm\n")
        self.add("CAT-01", deps="AUTH-01", body="- AC-1 [test] x\n\n## Questions\n- Resolved (default): yes\n- Which colour?\n")
        self.add("ORD-01", group="BG-3", deps="CAT-01")
        self.add("ADM-01", group="BG-3")
        self.write("docs/deploy.md", "## Your to-dos\n| To do | Needed by |\n|---|---|\n| Buy domain | M1 |\n\n## Rollback\n")
        self.commit()
        self.lane("ADM-01", status="in-progress")

    def test_text_matches_git(self):
        out = self.fw("progress", "--text")
        for x in ("1 of 4 done, 1 running, 1 ready, 1 waiting", "M0 BG-1: 1/1 done", "lane ADM-01: running",
                  "question CAT-01: Which colour?", "verdict wanted: AUTH-01 AC-1", "to do by M1: Buy domain"):
            self.assertIn(x, out)
        self.assertNotIn("Resolved", out)

    def test_page_holds_the_data_and_cannot_be_broken_out_of(self):
        self.add("CAT-01", deps="AUTH-01", extra="", body="- AC-1 x\n## Questions\n- </script><b>hi\n")
        self.commit("docs: q")
        self.fw("gate", "quick")
        self.fw("progress")
        html = (self.root / ".fw/progress.html").read_text(encoding="utf-8")
        self.assertEqual(html.count("</script>"), 1)
        data = json.loads(re.search(r"let data = (\{.*\});", html)[1])
        self.assertEqual(data["counts"], {"done": 1, "running": 1, "ready": 1, "waiting": 1})
        self.assertEqual(data["gates"]["quick"]["result"], "passed")
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_live_page_follows_git(self):
        proc = subprocess.Popen([sys.executable, str(REPO / "framework/fw"), "progress", "--serve", "--port", "0"],
                                cwd=self.root, env=self.env, stdout=subprocess.PIPE, encoding="utf-8")
        try:
            url = re.match(r"(http://127\.0\.0\.1:\d+)", proc.stdout.readline())[1]
            get = lambda: json.load(urllib.request.urlopen(url + "/data", timeout=20))
            self.assertEqual(get()["counts"]["done"], 1)
            self.add("CAT-01", status="done")
            self.commit("docs: done")
            self.assertEqual(get()["counts"]["done"], 2)
            bad = urllib.request.Request(url + "/data", headers={"Host": "evil.example"})
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(bad, timeout=20)
        finally:
            proc.kill()
            proc.wait()
            proc.stdout.close()

    def test_empty_project(self):
        shutil.rmtree(self.root / "docs")
        self.commit("chore: empty")
        self.assertIn("0 of 0 done", self.fw("progress", "--text"))


class Cost(Repo):
    def call(self, mid, n, out=10):
        return {"type": "assistant", "message": {"id": mid, "usage": {
            "input_tokens": 1, "cache_read_input_tokens": n - 1, "cache_creation_input_tokens": 0, "output_tokens": out}}}

    def test_numbers_match_transcripts(self):
        self.commit()
        home = self.tmp / "claude"
        slug = re.sub(r"[^A-Za-z0-9]", "-", str(self.root))
        agents = home / "projects" / slug / "s1/subagents"
        agents.mkdir(parents=True)

        def put(path, *events):
            path.write_text("\n".join(json.dumps(e) for e in events) + "\nbroken line\n", encoding="utf-8")

        put(home / "projects" / slug / "s1.jsonl", {"type": "user", "message": {"content": "<command-name>/app-build</command-name>"}},
            self.call("m1", 30_000), self.call("m1", 30_000), self.call("m2", 40_000))      # m1 is logged twice
        put(agents / "agent-a.jsonl", {"type": "user", "message": {"content": "build feat/CAT-01-x"}}, self.call("m3", 50_000))
        (agents / "agent-a.meta.json").write_text('{"agentType": "builder"}')
        other = home / "projects" / (slug + "2")
        other.mkdir()
        put(other / "x.jsonl", self.call("m9", 999_000))                                    # another project
        self.write(".fw/merges.jsonl", '{"id": "CAT-01", "result": "gate"}\n{"id": "CAT-01", "result": "merged"}\n')
        out = self.fw("cost", "--home", str(home))
        self.assertRegex(out, r"/app-build\s+session\s+1\s+30k\s+40k\s+70k")
        self.assertRegex(out, r"CAT-01\s+builder\s+1\s+50k\s+50k\s+50k")
        self.assertIn("total input 120k", out)
        self.assertIn("1 merged, sent back 1 (CAT-01 1x)", out)
        self.assertIn("started at 50k (target 25k)", out)

    def test_nothing_yet(self):
        self.commit()
        self.assertIn("no transcripts", self.fw("cost", "--home", str(self.tmp)))


class Guide(unittest.TestCase):
    text = (REPO / "GUIDE.md").read_text(encoding="utf-8")
    skills = {f.parent.name for f in (REPO / ".claude/skills").glob("*/SKILL.md")}

    def test_every_skill_is_in_it_and_every_command_exists(self):
        self.assertEqual(len(self.skills), 10)
        for s in self.skills:
            self.assertIn(f"### /{s}\n", self.text)
        named = set(re.findall(r"/(app-[a-z]+)", self.text + (REPO / "README.md").read_text(encoding="utf-8")))
        self.assertEqual(named - self.skills, set())

    def test_limits_the_user_set_reach_later_sessions(self):
        # pilot lesson: a limit said in /app-start was lost before /app-plan
        head = "Constraints the user set"
        self.assertIn(f"## {head}", (REPO / "framework/templates/brief.md").read_text(encoding="utf-8"))
        self.assertIn(head, (REPO / ".claude/skills/app-start/SKILL.md").read_text(encoding="utf-8"))
        for s in ("app-design", "app-plan"):
            self.assertIn("Constraints in the brief bind", (REPO / f".claude/skills/{s}/SKILL.md").read_text(encoding="utf-8"))

    def test_works_without_ecc(self):
        for f in [*(REPO / ".claude").rglob("*.md")]:
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"\becc:|plugins/cache", f)

    def test_it_is_current(self):
        r = subprocess.run([sys.executable, str(REPO / "framework/fw"), "guide", "--check"], cwd=REPO, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_fw_commands_it_names_exist(self):
        r = subprocess.run([sys.executable, str(REPO / "framework/fw"), "--help"], capture_output=True, encoding="utf-8")
        files = [REPO / "GUIDE.md", *(REPO / ".claude").glob("*/*/SKILL.md"), *(REPO / ".claude/agents").glob("*.md")]
        for f in files:
            for cmd in re.findall(r"(?:`|framework/)fw ([a-z]+)", f.read_text(encoding="utf-8")):
                self.assertRegex(r.stdout, rf"\b{cmd}\b", f"{f}: fw {cmd}")


if __name__ == "__main__":
    unittest.main()
