# SPDX-License-Identifier: AGPL-3.0-or-later
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import export_web
import godot
import newgame
import shot
import web_play

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
CAN_EXPORT = godot.binary_path().exists() and export_web.template_path().exists()


def has_playwright():
    try:
        return subprocess.run(["node", "-e", "require('playwright')"],
                              capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


class IndexTest(unittest.TestCase):
    def test_index_page_escapes_and_links(self):
        page = export_web.index_page([{"id": "a-b", "title": "<A&B>", "template": "sort",
                                       "stage": "demo"}])
        self.assertIn('<a href="a-b/">&lt;A&amp;B&gt;</a>', page)
        self.assertIn('name="viewport"', page)
        self.assertIn("No demos yet.", export_web.index_page([]))

    def test_play_problems(self):
        plan = {"level": 1, "moves": 3}
        ok = {"started": True, "errors": [], "marks": ["TAPOWL won level 1"]}
        self.assertEqual(web_play.problems(ok, plan), [])
        self.assertEqual(web_play.problems({**ok, "marks": []}, {"steps": []}), [])
        self.assertIn("level 1 was not won", web_play.problems({**ok, "marks": []}, plan)[0])
        self.assertEqual(len(web_play.problems({"started": False, "errors": ["x"]}, {})), 2)

    def test_page_url(self):
        for base in ("https://x.github.io/r/g", "https://x.github.io/r/g/",
                     "https://x.github.io/r/g/index.html"):
            self.assertEqual(web_play.page_url(base), "https://x.github.io/r/g/index.html")

    def test_missing_godot_or_template_is_reported(self):
        if CAN_EXPORT:
            self.skipTest("export prerequisites present")
        with self.assertRaises(export_web.ExportError):
            export_web.export("any", "/nonexistent")


@unittest.skipUnless(CAN_EXPORT or REQUIRED, "Godot or web template missing (setup_godot.sh --web)")
class ExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        (cls.root / "games").mkdir()
        newgame.create("web-game", "Web Game", "blank", root=cls.root)
        cls.out = cls.root / "out"
        cls.report = export_web.export("web-game", cls.out, root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_export_files_and_size(self):
        for name in ("index.html", "index.js", "index.wasm", "index.pck"):
            self.assertTrue((self.out / name).exists(), name)
        self.assertGreater(self.report["wasm"], 1_000_000)
        self.assertLess(self.report["pck"], 1_000_000)

    def test_parse_error_fails_even_if_godot_exits_zero(self):
        root = self.root / "broken"
        shutil.copytree(self.root / "games", root / "games",
                        ignore=shutil.ignore_patterns(".godot"))
        rules = root / "games" / "web-game" / "project" / "rules" / "rules.gd"
        rules.write_text(rules.read_text() + "\nfunc broken(:\n")
        with self.assertRaisesRegex(export_web.ExportError, "(?i)parse"):
            export_web.export("web-game", root / "out", root=root)

    def test_relative_site_dir(self):
        cwd = os.getcwd()
        os.chdir(self.root)
        try:
            reports = export_web.build_site("site", root=self.root)
        finally:
            os.chdir(cwd)
        self.assertEqual(reports, [])
        self.assertIn("No demos yet.", (self.root / "site" / "index.html").read_text())
        report = export_web.export("web-game", Path(os.path.relpath(self.root / "rel")),
                                   root=self.root)
        self.assertTrue(Path(report["out"]).is_absolute())
        self.assertTrue((self.root / "rel" / "index.pck").exists())

    @unittest.skipUnless(has_playwright(), "Node Playwright not available")
    def test_screenshot(self):
        png = self.root / "shot.png"
        result = shot.shot(self.out, png, wait=1.0)
        self.assertTrue(result["started"], result)
        self.assertEqual(result["errors"], [])
        self.assertGreater(png.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
