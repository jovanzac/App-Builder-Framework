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

    def test_unknown_and_finished_lanes(self):
        self.fw("resume", "NOPE-1", code=2)
        self.lane("CAT-01")
        self.assertIn("finished", self.fw("resume", "CAT-01", code=2))


class Agents(unittest.TestCase):
    def test_four_agents_and_reviewers_cannot_edit(self):
        files = {f.stem: f.read_text(encoding="utf-8") for f in (REPO / ".claude/agents").glob("*.md")}
        self.assertEqual(set(files), {"builder", "reviewer", "security-reviewer", "architect"})
        self.assertIn("isolation: worktree", files["builder"])
        for name in ("reviewer", "security-reviewer", "architect"):
            tools = next(x for x in files[name].splitlines() if x.startswith("tools:"))
            self.assertNotIn("Edit", tools)
            self.assertNotIn("Write", tools)


if __name__ == "__main__":
    unittest.main()
