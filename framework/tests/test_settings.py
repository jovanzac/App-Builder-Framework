"""Settings that must do something, and the pieces that use them."""
import json
import re
import sys
import unittest

from test_fw import PY, REPO, Repo, feature
from fw.shot import browser


class Dials(Repo):
    def test_bad_settings_are_reported(self):
        self.project.update(dials={"modules.sync.tests": "production", "flavour": "poc", "tests": "huge"},
                            lanes={"runner": "carrier-pigeon"})
        self.save()
        out = self.fw("validate", code=1)
        self.assertIn("dial 'flavour'", out)
        self.assertIn("'huge' is not a tier", out)
        self.assertIn("lanes.runner", out)
        self.assertNotIn("modules.sync.tests", out)

    def test_tests_dial_decides_evidence(self):
        self.add("CAT-01", status="done")
        self.fw("validate", code=1)
        self.project["dials"] = {"modules.cat.tests": "poc"}
        self.save()
        self.fw("validate")
        self.project.update(tier="poc", dials={"modules.cat.tests": "production"})
        self.save()
        self.fw("validate", code=1)

    def test_tests_dial_holds_a_merge(self):
        self.project.update(tier="poc", dials={"modules.cat.tests": "standard"})
        self.save()
        self.add("CAT-01")
        self.commit()
        self.lane("CAT-01", test=False)
        self.assertIn("evidence", self.fw("merge", code=3))

    def test_review_dial_and_runner_reach_the_wave(self):
        self.project.update(dials={"modules.cat.review": "standard"},
                            lanes={"runner": "sessions", "tools": ["docs", "browser", "figma"]})
        self.save()
        self.add("CAT-01")
        self.add("ORD-01", group="BG-3")
        self.commit()
        w = json.loads(self.fw("wave", "--json"))
        self.assertEqual({x["id"]: x["review"] for x in w["start"]}, {"CAT-01": True, "ORD-01": False})
        self.assertEqual((w["runner"], w["agent"], w["extraTools"]), ("sessions", "general-purpose", ["figma"]))

    def test_planning_model_is_shown(self):
        self.project.update(stage={"M0": "plan"}, models={"plan": "opus"})
        self.save()
        self.assertIn("planning model: opus", self.fw("stage"))


class SharedLanes(Repo):
    def wave(self, *args):
        w = json.loads(self.fw("wave", "--json", *args))
        return {x["id"]: [y["id"] for y in x["with"]] for x in w["start"]}

    def test_small_features_in_one_module_share(self):
        self.add("CAT-01")
        self.add("CAT-02", deps="CAT-01")
        self.add("CAT-03", deps="CAT-02")
        self.add("CAT-04", deps="CAT-03")
        self.add("ORD-01", group="BG-3", extra="care: [novel]\n")
        self.add("ORD-02", group="BG-3", deps="ORD-01")
        self.commit()
        self.assertEqual(self.wave(), {"CAT-01": ["CAT-02", "CAT-03"], "ORD-01": []})

    def test_not_across_modules_or_when_it_could_run_alone(self):
        self.add("CAT-01", touches="cat/a")
        self.add("CAT-02", touches="cat/b")
        self.add("ORD-01", deps="CAT-01", group="BG-3")
        self.commit()
        self.assertEqual(self.wave(), {"CAT-01": [], "CAT-02": []})

    def test_shared_lane_merges_as_one(self):
        self.add("CAT-01")
        self.add("CAT-02", deps="CAT-01")
        self.commit()
        tree = self.lane("CAT-01")
        self.add("CAT-02", where=tree, deps="CAT-01", status="in-progress")
        self.commit("feat: more", tree)
        self.assertIn("still in progress: CAT-02", self.fw("merge", code=3))
        self.add("CAT-02", where=tree, deps="CAT-01", status="done")
        self.write("tests/t2.py", "def test_cat_02_ac_1(): pass\n", tree)
        self.commit("feat: both", tree)
        self.assertIn("1 merged", self.fw("merge"))
        self.assertIn("everything is done", self.fw("wave"))

    def test_track(self):
        self.add("CAT-01", extra="track: mobile\n")
        self.add("ORD-01", group="BG-3")
        self.commit()
        self.assertEqual(self.wave("--track", "mobile"), {"CAT-01": []})


class Escalation(Repo):
    def model(self):
        return json.loads(self.fw("wave", "--json"))["start"][0]["model"]

    def setUp(self):
        super().setUp()
        self.add("CAT-01")
        self.commit()

    def test_review_note_moves_up(self):
        self.assertEqual(self.model(), "sonnet")
        self.fw("note", "CAT-01", "--why", "wrong boundary")
        self.assertEqual(self.model(), "opus")

    def test_two_gate_failures_inside_the_lane(self):
        self.project["gates"]["quick"] = [f'{PY} -c "raise SystemExit(1)"']
        self.save()
        self.commit()
        tree = self.lane("CAT-01", status="in-progress")
        for _ in range(2):
            self.fw("gate", "quick", code=1, cwd=tree)
        out = self.fw("wave")
        self.assertIn("model opus", out)
        # counted neither as merges nor against the lane suggestion
        self.assertIn("suggested lanes 3,", out)


class Secrets(Repo):
    def test_full_gate_scans_tracked_files(self):
        self.project["gates"]["full"] = [f'{PY} -c "pass"']
        self.save()
        self.commit()
        self.assertIn("pass secrets scan", self.fw("gate", "full"))
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        self.write("src/a.py", f"k = '{key}'\n")
        self.commit()
        out = self.fw("gate", "full", code=1)
        self.assertIn("src/a.py: contains what looks like a AWS key", out)
        self.assertNotIn(key, out)


class Overrides(Repo):
    def test_stepping_past_a_rule_is_remembered(self):
        self.add("CAT-01")
        self.commit()
        for _ in range(3):
            self.fw("wave", "--allow-overlap")
        self.fw("stage", "--unlock")
        self.assertIn("rule stepped past 3 times: lanes do not overlap", self.fw("doctor", code=1))


class Stages(Repo):
    def test_approving_a_plan_covers_every_written_milestone(self):
        self.project["stage"] = {"M0": "plan"}
        self.save()
        self.add("AUTH-01", group="BG-1")
        self.add("CAT-01", group="BG-2")
        self.fw("stage", "M0", "--advance", "--approved")
        stage = json.loads((self.root / "project.json").read_text(encoding="utf-8"))["stage"]
        self.assertEqual(stage, {"M0": "build", "M1": "build"})


class PullRequests(Repo):
    def setUp(self):
        super().setUp()
        self.project["lanes"] = {"merge": "pr"}
        self.save()
        self.add("CAT-01")
        self.commit()
        self.git("init", "-q", "--bare", str(self.tmp / "origin.git"))
        self.git("remote", "add", "origin", str(self.tmp / "origin.git"))
        self.git("push", "-q", "origin", "main")
        fake = self.tmp / "gh.py"
        fake.write_text(f"import sys, pathlib\npathlib.Path(r'{self.tmp / 'gh.log'}').write_text('|'.join(sys.argv[1:]))\n"
                        "print('https://example.invalid/pull/1')\n")
        self.env["FW_GH"] = f"{sys.executable}|{fake}"
        self.tree = self.lane("CAT-01")

    def test_needs_a_yes_then_pushes_and_opens(self):
        self.assertIn("user's OK", self.fw("merge", code=2))
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/feat/*").stdout, "")
        out = self.fw("merge", "--approved")
        self.assertIn("pull request: https://example.invalid/pull/1", out)
        self.assertIn("feat/CAT-01-x", self.git("ls-remote", "origin").stdout)
        args = (self.tmp / "gh.log").read_text()
        self.assertIn("--base|main|--head|feat/CAT-01-x|--title|feat: CAT-01", args)
        self.assertNotIn("merge: CAT-01", self.git("log", "main", "--oneline").stdout)

    def test_gates_still_decide(self):
        self.project["gates"] = {"quick": [f'{PY} -c "raise SystemExit(1)"']}
        self.save()
        self.commit()
        self.assertIn("NOT MERGED (gate)", self.fw("merge", "--approved", code=3))
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/feat/*").stdout, "")

    def test_lane_is_cleared_once_merged_elsewhere(self):
        self.fw("merge", "--approved")
        self.git("merge", "-q", "--no-ff", "-m", "Merge pull request", "feat/CAT-01-x")
        self.assertIn("CAT-01: merged, lane removed", self.fw("merge", "--approved"))
        self.assertFalse(self.tree.exists())


class Waves(Repo):
    def claude_home(self):
        home = self.tmp / "claude"
        d = home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.root))
        (d / "s/subagents").mkdir(parents=True)
        return home, d

    def test_tokens_per_wave_and_live_criteria(self):
        self.add("CAT-01", body="- AC-1 [test] a\n- AC-2 [test] b\n")
        self.commit()
        self.fw("wave", "--json")
        self.fw("wave", "--json")                                # asking twice is one wave
        home, d = self.claude_home()
        (d / "s/subagents/a.meta.json").write_text('{"agentType": "builder"}')
        call = {"type": "assistant", "message": {"id": "m", "usage": {"input_tokens": 42_000, "output_tokens": 7_000}}}
        (d / "s/subagents/a.jsonl").write_text(
            json.dumps({"type": "user", "message": {"content": "feat/CAT-01-x"}}) + "\n" + json.dumps(call) + "\n")
        out = self.fw("cost", "--home", str(home))
        self.assertIn("wave 1: CAT-01  input 42k, output 7k", out)
        self.assertIn("largest: CAT-01 by builder, 100%", out)
        tree = self.lane("CAT-01", status="in-progress")
        self.write("docs/modules/cat/features/CAT-01-x.md",
                   feature("CAT-01", status="in-progress", body="- AC-1 [test] a\n- AC-2 [test] b\n"), tree)
        self.commit("feat: half", tree)
        self.assertIn("lane CAT-01: running 1/2 criteria", self.fw("progress", "--text"))

    def test_reopened_features_are_counted(self):
        self.add("CAT-01", status="done")
        self.commit()
        self.add("CAT-01", status="planned")
        self.commit("docs: reopen")
        home, d = self.claude_home()
        (d / "s.jsonl").write_text(json.dumps({"type": "assistant", "message": {"id": "m", "usage": {"input_tokens": 5}}}))
        self.assertIn("features reopened 1", self.fw("cost", "--home", str(home)))

    def test_snapshot_address_is_remembered(self):
        self.fw("progress", "--url", "https://example.invalid/p")
        self.commit()
        self.assertIn("publish it at https://example.invalid/p", self.fw("progress"))


class Shot(Repo):
    def test_takes_a_picture_of_a_project_file(self):
        if not browser():
            self.skipTest("no browser here")
        self.write("page.html", "<h1>hello</h1>")
        self.fw("shot", "page.html", "docs/evidence/a.png")
        self.assertEqual((self.root / "docs/evidence/a.png").read_bytes()[:4], b"\x89PNG")

    def test_starts_the_app_and_stops_it(self):
        if not browser():
            self.skipTest("no browser here")
        self.write("app.py", "import http.server, os, pathlib\n"
                   "pathlib.Path(os.environ['DATA'], 'x').write_text('x')\n"
                   "pathlib.Path('pid.txt').write_text(os.environ['PORT'])\n"
                   "http.server.ThreadingHTTPServer(('127.0.0.1', int(os.environ['PORT'])), http.server.SimpleHTTPRequestHandler).serve_forever()\n")
        self.project["run"] = {"cmd": f"{PY} app.py", "env": {"PORT": "{port}", "DATA": "{data}"}}
        self.save()
        self.fw("shot", "@", "docs/a.png")
        self.assertTrue((self.root / "docs/a.png").exists())
        import socket
        with socket.socket() as s:
            self.assertNotEqual(s.connect_ex(("127.0.0.1", int((self.root / "pid.txt").read_text()))), 0)

    def test_cookie_and_true_phone_width(self):
        if not browser():
            self.skipTest("no browser here")
        # reports the width and cookie it really saw
        self.write("app.py", "import http.server, os, pathlib\n"
                   "class H(http.server.BaseHTTPRequestHandler):\n"
                   "    def do_GET(self):\n"
                   "        with open('seen.txt', 'a') as f: f.write(f\"{self.path} {self.headers.get('Cookie')}\\n\")\n"
                   "        self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('X-Frame-Options', 'DENY'); self.end_headers()\n"
                   "        self.wfile.write(b'<script>fetch(\"/w?\" + innerWidth)</script>')\n"
                   "    def log_message(self, *a): pass\n"
                   "http.server.ThreadingHTTPServer(('127.0.0.1', int(os.environ['PORT'])), H).serve_forever()\n")
        self.project["run"] = {"cmd": f"{PY} app.py", "env": {"PORT": "{port}"}}
        self.save()
        self.fw("shot", "@board", "a.png", "--cookie", "me=sam")
        seen = (self.root / "seen.txt").read_text()
        self.assertIn("/board me=sam", seen)
        self.assertIn("/w?390 me=sam", seen)

    def test_app_that_does_not_start(self):
        self.fw("shot", "@", "a.png", code=2)
        self.project["run"] = {"cmd": f'{PY} -c "raise SystemExit(3)"'}
        self.save()
        self.assertIn("did not come up", self.fw("shot", "@", "a.png", code=1))

    def test_local_only(self):
        for url in ("https://example.com/", "../outside.html", "missing.html"):
            self.fw("shot", url, "a.png", code=2)
        self.write("page.html", "x")
        for out in ("../a.png", "a.exe"):
            self.fw("shot", "page.html", out, code=2)


class EverySettingIsUsed(unittest.TestCase):
    def test_template_keys_are_read_somewhere(self):
        p = json.loads((REPO / "framework/templates/project.json").read_text(encoding="utf-8"))
        code = "".join(f.read_text(encoding="utf-8") for f in (REPO / "framework/fw").glob("*.py"))
        keys = [k for k in p] + [k for v in p.values() if isinstance(v, dict) for k in v if not k.startswith("M")]
        for k in keys:
            # gate levels are looked up by the name given on the command line
            self.assertTrue(f'"{k}"' in code or f"'{k}'" in code, k)


class NoForeignReferences(unittest.TestCase):
    def test_framework_names_no_other_project(self):
        import subprocess
        r = subprocess.run(["git", "grep", "-niE", "family.?" + "tree"], cwd=REPO, capture_output=True, encoding="utf-8")
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
