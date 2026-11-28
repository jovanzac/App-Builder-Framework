"""F8: the look chosen from mockups (fw look, fw shot of a file, lens), and the adviser's guide."""
import re
import shutil
import struct
import subprocess
import sys
import unittest
import zlib

from test_fw import REPO, Repo
from fw.shot import browser

GUIDES = REPO / "framework/guides"
PAGE = ('<!doctype html><script>document.documentElement.dataset.theme = '
        'new URLSearchParams(location.search).get("theme") || "light"</script><h1>{}</h1>')


def first_pixel(png):
    """(r, g, b) of the top-left pixel. For the first pixel every PNG filter leaves the byte as it is."""
    pos, ihdr, data = 8, None, b""
    while pos < len(png):
        n, kind = struct.unpack(">I4s", png[pos:pos + 8])
        body = png[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            ihdr = body
        elif kind == b"IDAT":
            data += body
        pos += 12 + n
    assert ihdr[8] == 8 and ihdr[9] in (2, 6), "8-bit RGB or RGBA"
    raw = zlib.decompress(data)
    return tuple(raw[1:4])


class Look(Repo):
    def directions(self):
        self.write("docs/design/a-calm/home.html", PAGE.format("calm home"))
        self.write("docs/design/a-calm/list.html", PAGE.format("calm list"))
        self.write("docs/design/a-calm/note.md", "# Calm\n- Quiet, for daily use <b>\n")
        self.write("docs/design/b-dense/home.html", PAGE.format("dense home"))
        self.write("docs/design/explored/old/home.html", PAGE.format("old"))

    def test_compare_page_from_the_folders(self):
        self.directions()
        out = self.fw("look")
        self.assertIn("2 directions (a-calm, b-dense), screens: home, list", out)
        self.assertIn("file:", out)
        page = (self.root / "docs/design/compare.html").read_text(encoding="utf-8")
        for x in ('src="a-calm/home.html?theme=light"', 'src="b-dense/home.html?theme=light"', 'src="a-calm/list.html?theme=light"',
                  "A · calm", "B · dense", "no list screen here", "Quiet, for daily use &lt;b&gt;"):
            self.assertIn(x, page)
        self.assertNotIn("explored", page)

    def test_current_look_comes_first(self):
        self.directions()
        self.write("docs/design/chosen/home.html", PAGE.format("current"))
        self.assertIn("3 directions (chosen, a-calm, b-dense)", self.fw("look"))
        page = (self.root / "docs/design/compare.html").read_text(encoding="utf-8")
        self.assertLess(page.index("Current look"), page.index("A · calm"))

    def test_nothing_to_compare(self):
        self.assertIn("no directions yet", self.fw("look", code=2))
        self.write("docs/design/a-calm/note.md", "no pages")
        self.fw("look", code=2)

    def test_shots_of_every_screen(self):
        if not browser():
            self.skipTest("no browser here")
        self.write("docs/design/a-calm/home.html", PAGE.format("calm"))
        self.fw("look", "--shots")
        for size in ("phone", "desktop"):
            for theme in ("light", "dark"):
                f = self.root / f".fw/look/a-calm/home-{size}-{theme}.png"
                self.assertEqual(f.read_bytes()[:4], b"\x89PNG", f)


class ShotOfAFile(Repo):
    def test_phone_width_is_true_for_a_file(self):
        # mockups are files, and a phone mockup in a 500 px window is not a phone mockup
        if not browser():
            self.skipTest("no browser here")
        self.write("docs/design/a/w.html", "<style>html{background:#00f}</style><script>"
                   "if (innerWidth < 450) document.documentElement.style.background = '#f00'</script>")
        self.fw("shot", "docs/design/a/w.html", "phone.png")
        self.fw("shot", "docs/design/a/w.html", "desk.png", "--size", "1280x800")
        self.assertEqual(first_pixel((self.root / "phone.png").read_bytes()), (255, 0, 0))
        self.assertEqual(first_pixel((self.root / "desk.png").read_bytes()), (0, 0, 255))

    def test_query_reaches_the_page(self):
        if not browser():
            self.skipTest("no browser here")
        self.write("p.html", "<style>html{background:#00f}</style><script>"
                   "if (location.search == '?theme=dark') document.documentElement.style.background = '#f00'</script>")
        self.fw("shot", "p.html?theme=dark", "a.png", "--size", "1280x800")
        self.assertEqual(first_pixel((self.root / "a.png").read_bytes()), (255, 0, 0))


class LensBringsTheLook(Repo):
    def setUp(self):
        super().setUp()
        shutil.copytree(GUIDES, self.root / "framework/guides")
        self.project["modules"] = {"cat": ["src/cat/**"]}
        self.save()
        self.write("src/cat/a.py", "x = 1\n")
        self.add("CAT-01", body="## Acceptance criteria\n- AC-1 [judge] The list screen shows every item\n")
        self.add("CAT-02", body="## Acceptance criteria\n- AC-1 [test] Totals add up in the database\n")
        self.commit()

    def test_only_with_a_chosen_look_and_only_for_screens(self):
        self.assertNotIn("docs/design/system.md", self.fw("lens", "CAT-01", "--names"))
        self.write("docs/design/system.md", "# Design system\nUse --accent for the primary action only.\n")
        self.assertIn("docs/design/system.md", self.fw("lens", "CAT-01", "--names"))
        self.assertIn("Use --accent for the primary action only.", self.fw("lens", "CAT-01"))
        self.assertNotIn("docs/design/system.md", self.fw("lens", "CAT-02", "--names"))


class Adviser(unittest.TestCase):
    """/app-help is only as right as the guide and the flags it prints."""

    def test_fw_flags_named_anywhere_exist(self):
        files = [REPO / "GUIDE.md", REPO / "framework/HANDBOOK.md", *(REPO / ".claude").glob("*/*/SKILL.md"), *(REPO / ".claude/agents").glob("*.md")]
        helps = {}
        for f in files:
            for cmd, rest in re.findall(r"fw ([a-z]+)((?: [^`\n]*?)?)(?:`|$)", f.read_text(encoding="utf-8"), re.M):
                if cmd not in helps:
                    r = subprocess.run([sys.executable, str(REPO / "framework/fw"), cmd, "--help"], capture_output=True, encoding="utf-8")
                    helps[cmd] = r.stdout
                for flag in re.findall(r"(?<![\w-])(--[a-z][a-z-]*)", rest):
                    self.assertIn(flag, helps[cmd], f"{f.name}: fw {cmd} {flag}")

    def test_the_look_sits_between_design_and_plan(self):
        design = (REPO / ".claude/skills/app-design/SKILL.md").read_text(encoding="utf-8")
        plan = (REPO / ".claude/skills/app-plan/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Next: `/app-look`", design)
        self.assertIn("docs/design/system.md", plan)
        self.assertIn("design-system.md", (REPO / ".claude/skills/app-look/SKILL.md").read_text(encoding="utf-8"))
        self.assertTrue((REPO / "framework/templates/design-system.md").exists())

    def test_the_adviser_only_reads(self):
        text = (REPO / ".claude/skills/app-help/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("never acts", text)
        self.assertNotRegex(text, r"--advance|--approved|git (add|commit)")


if __name__ == "__main__":
    unittest.main()
