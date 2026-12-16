# SPDX-License-Identifier: AGPL-3.0-or-later
"""Block template specifics: scaffold, rules tests, generated levels, bots and gates.

Template-wide checks (files, rules functions, gates) are in tools/test_templates.py.
"""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

import export_web
import godot
import levels
import newgame
import playtest
import verify
import web_play
from test_sort import has_playwright

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "templates" / "block" / "project" / "rules" / "levels.gd"


def fixture_count():
    return len(re.findall(r'^\t\{"board"', FIXTURES.read_text(), re.M))


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "games").mkdir()
            game = newgame.create("block-game", "Block Game", "block", root=root)
            data = json.loads((game / "game.json").read_text())
            self.assertEqual(data["template"], "block")
            self.assertGreaterEqual(fixture_count(), 6)
            for rel in ("project/rules/rules.gd", "project/rules/solver.gd",
                        "project/rules/shapes.gd", "project/rules/levels.gd",
                        "tests/test_rules.gd"):
                self.assertTrue((game / rel).is_file(), rel)


class HeadlessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not godot.binary_path().exists():
            if REQUIRED:
                raise AssertionError(f"Godot missing at {godot.binary_path()}")
            raise unittest.SkipTest("Godot not installed; run tools/setup_godot.sh")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        (cls.root / "games").mkdir()
        newgame.create("block-game", "Block Game", "block", root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_gates_on_30_levels(self):
        out = []
        results = verify.verify("block-game", ["rules", "solvable", "difficulty"],
                                root=self.root, out=_Lines(out))
        self.assertEqual(set(results.values()), {"pass"}, "".join(out))

    def test_levels_dump(self):
        rows = levels.dump("block-game", 30, root=self.root)
        self.assertEqual([r["level"] for r in rows], list(range(1, 31)))
        pieces = [r["pieces"] for r in rows]
        self.assertEqual(pieces, sorted(pieces))
        self.assertEqual([r["steps"] for r in rows], pieces)
        self.assertIn("| level | board | holes | pieces |", levels.table(rows))

    def test_web_plan_and_touch_play_win_level_1(self):
        plan = web_play.make_plan("block-game", root=self.root)
        taps = [s["tap"] for s in plan["steps"] if "tap" in s]
        self.assertEqual(len(taps), 1 + 2 * plan["moves"])
        self.assertTrue(all(0 < x < 390 and 0 < y < 844 for x, y in taps), taps)
        if not export_web.template_path().exists() or not has_playwright():
            if REQUIRED:
                raise AssertionError("web template or playwright missing")
            self.skipTest("web template or playwright missing")
        out = export_web.export("block-game", root=self.root)["out"]
        result = web_play.play(out, plan, self.root / "play")
        self.assertEqual(web_play.problems(result, plan), [])
        self.assertIn("TAPOWL won level 1", result["marks"])

    def test_greedy_wins_early_levels(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                run = playtest.run("block-game", "greedy", episodes=3, level=level,
                                   max_steps=60, root=self.root)
                self.assertEqual(run["wins"], 3, run)

    def test_random_and_idle_bots(self):
        level = fixture_count()
        random_run = playtest.run("block-game", "random", episodes=10, level=level,
                                  max_steps=40, root=self.root)
        self.assertEqual(random_run["episodes"], 10)
        greedy = playtest.run("block-game", "greedy", episodes=10, level=level,
                              max_steps=40, root=self.root)
        self.assertLess(greedy["avg_steps"], random_run["avg_steps"])
        idle = playtest.run("block-game", "idle", episodes=3, max_steps=5, root=self.root)
        self.assertEqual((idle["wins"], idle["timeouts"]), (0, 3))


class _Lines:
    def __init__(self, sink):
        self.sink = sink

    def write(self, text):
        self.sink.append(text)

    def flush(self):
        pass


if __name__ == "__main__":
    unittest.main()
