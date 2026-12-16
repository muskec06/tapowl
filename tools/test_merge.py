# SPDX-License-Identifier: AGPL-3.0-or-later
"""Merge template specifics: scaffold, generator gates, level dump, web play and bots.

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
FIXTURES = ROOT / "templates" / "merge" / "project" / "rules" / "levels.gd"


def fixture_count():
    return len(re.findall(r'^\t\{"board"', FIXTURES.read_text(), re.M))


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "games").mkdir()
            game = newgame.create("merge-game", "Merge Game", "merge", root=root)
            data = json.loads((game / "game.json").read_text())
            self.assertEqual(data["template"], "merge")
            self.assertGreaterEqual(fixture_count(), 6)
            for rel in ("project/rules/rules.gd", "project/rules/solver.gd",
                        "project/rules/levels.gd", "project/rules/generator.gd", "tests/test_rules.gd"):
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
        newgame.create("merge-game", "Merge Game", "merge", root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_gates_on_30_levels(self):
        out = []
        results = verify.verify("merge-game", ["rules", "solvable", "difficulty"],
                                root=self.root, out=_Lines(out))
        self.assertEqual(set(results.values()), {"pass"}, "".join(out))

    def test_levels_dump(self):
        rows = levels.dump("merge-game", 30, root=self.root)
        self.assertEqual([r["level"] for r in rows], list(range(1, 31)))
        steps = [r["steps"] for r in rows]
        self.assertEqual(steps, sorted(steps))
        self.assertGreater(steps[-1], steps[0])
        self.assertTrue(all(r["moves"] >= r["steps"] for r in rows), rows)

    def test_web_plan_and_touch_play_win_level_1(self):
        plan = web_play.make_plan("merge-game", root=self.root)
        taps = [s["tap"] for s in plan["steps"] if "tap" in s]
        self.assertEqual(len(taps), 1 + 2 * plan["moves"])
        self.assertTrue(all(0 < x < 390 and 0 < y < 844 for x, y in taps), taps)
        if not export_web.template_path().exists() or not has_playwright():
            if REQUIRED:
                raise AssertionError("web template or playwright missing")
            self.skipTest("web template or playwright missing")
        out = export_web.export("merge-game", root=self.root)["out"]
        result = web_play.play(out, plan, self.root / "play")
        self.assertEqual(web_play.problems(result, plan), [])
        self.assertIn("TAPOWL won level 1", result["marks"])

    def test_greedy_wins_early_levels(self):
        for level in range(1, 7):
            with self.subTest(level=level):
                run = playtest.run("merge-game", "greedy", episodes=2, level=level,
                                   max_steps=40, root=self.root)
                self.assertEqual(run["wins"], 2, run)

    def test_random_and_idle_bots(self):
        level = fixture_count()
        random_run = playtest.run("merge-game", "random", episodes=10, level=level,
                                  max_steps=40, root=self.root)
        self.assertEqual(random_run["episodes"], 10)
        greedy = playtest.run("merge-game", "greedy", episodes=10, level=level,
                              max_steps=40, root=self.root)
        self.assertLessEqual(greedy["avg_steps"], random_run["avg_steps"])
        self.assertEqual(greedy["wins"], 10)
        idle = playtest.run("merge-game", "idle", episodes=3, max_steps=5, root=self.root)
        self.assertEqual(idle["wins"], 0)


class _Lines:
    def __init__(self, sink):
        self.sink = sink

    def write(self, text):
        self.sink.append(text)

    def flush(self):
        pass


if __name__ == "__main__":
    unittest.main()
