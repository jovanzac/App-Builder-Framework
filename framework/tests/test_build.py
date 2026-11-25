"""Resuming lanes, and the form of the agents."""
import unittest

from test_fw import REPO, Repo


class Resume(Repo):
    def setUp(self):
        super().setUp()
        self.add("CAT-01")
        self.hooks_on()
        self.commit()

    def test_saves_unfinished_work_and_frees_the_branch(self):
        tree = self.lane("CAT-01", status="in-progress")
        self.write("src/half.py", "half done\n", tree)
        self.assertIn("feat/CAT-01-x", self.fw("resume", "CAT-01"))
        self.assertFalse(tree.exists())
        self.assertEqual(self.git("show", "feat/CAT-01-x:src/half.py").stdout, "half done\n")
        # the branch can be checked out somewhere else now
        self.git("worktree", "add", "-q", str(self.tmp / "again"), "feat/CAT-01-x")

    def test_locked_worktree_of_a_dead_agent(self):
        tree = self.lane("CAT-01", status="in-progress")
        self.git("worktree", "lock", str(tree))
        self.fw("resume", "CAT-01")
        self.assertFalse(tree.exists())

    def test_keeps_the_worktree_when_work_cannot_be_saved(self):
        tree = self.lane("CAT-01", status="in-progress")
        self.write("key.pem", "x", tree)
        self.assertIn("could not save", self.fw("resume", "CAT-01", code=1))
        self.assertTrue((tree / "key.pem").exists())

    def test_finished_lane_can_go_back(self):
        tree = self.lane("CAT-01")
        self.fw("resume", "CAT-01", "--back")
        self.assertFalse(tree.exists())
        self.git("worktree", "add", "-q", str(self.tmp / "again"), "feat/CAT-01-x")

    def test_folder_in_use_still_frees_the_branch(self):
        import os
        import subprocess
        import sys
        if os.name != "nt":
            self.skipTest("only Windows refuses to delete a folder in use")
        # inside the repo, as the harness places them
        tree = self.root / ".claude/worktrees/agent-1"
        self.git("worktree", "add", "-q", "-b", "feat/CAT-01-x", str(tree))
        self.write("src/a.py", "x = 1\n", tree)
        holder = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], cwd=tree)
        try:
            self.fw("resume", "CAT-01")
            self.git("worktree", "add", "-q", str(self.tmp / "again"), "feat/CAT-01-x")
            self.assertEqual(self.git("branch", "--show-current").stdout.strip(), "main")
        finally:
            holder.kill()
            holder.wait()

    def test_unknown_and_finished_lanes(self):
        self.fw("resume", "NOPE-1", code=2)
        self.lane("CAT-01")
        self.assertIn("finished", self.fw("resume", "CAT-01", code=2))


class Agents(unittest.TestCase):
    def test_five_agents_and_reviewers_cannot_edit(self):
        files = {f.stem: f.read_text(encoding="utf-8") for f in (REPO / ".claude/agents").glob("*.md")}
        self.assertEqual(set(files), {"builder", "reviewer", "security-reviewer", "architect", "evaluator"})
        self.assertIn("isolation: worktree", files["builder"])
        for name in ("reviewer", "security-reviewer", "architect", "evaluator"):
            tools = next(x for x in files[name].splitlines() if x.startswith("tools:"))
            self.assertNotIn("Edit", tools)
            self.assertNotIn("Write", tools)


if __name__ == "__main__":
    unittest.main()
