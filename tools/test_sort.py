# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sort template: scaffold a sort game, run its rules tests, bots and gates headless."""
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import export_web
import size
import godot
import levels
import newgame
import playtest
import verify
import web_play

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "templates" / "sort" / "project" / "rules" / "levels.gd"


def has_playwright():
    try:
        return subprocess.run(["node", "-e", "require('playwright')"],
                              capture_output=True, timeout=30).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def fixture_count():
    return len(re.findall(r'^\t\{"capacity"', FIXTURES.read_text(), re.M))


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_sort(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "games").mkdir()
            game = newgame.create("sort-game", "Sort Game", "sort", root=root)
            data = json.loads((game / "game.json").read_text())
            self.assertEqual(data["template"], "sort")
            self.assertEqual(data["playtest"]["levels"], 30)
            self.assertGreaterEqual(fixture_count(), 5)
            assets = {a["path"] for a in json.loads((game / "assets.json").read_text())["assets"]}
            for svg in (game / "project" / "art").glob("*.svg"):
                self.assertIn(f"project/art/{svg.name}", assets)
            for rel in ("project/rules/rules.gd", "project/rules/solver.gd",
                        "project/rules/generator.gd",
                        "project/rules/levels.gd", "tests/test_rules.gd"):
                self.assertTrue((game / rel).is_file(), rel)


class PlanTest(unittest.TestCase):
    def test_parse_plan(self):
        plan = web_play.parse_plan('x\nPLAN {"moves": 1, "steps": [{"tap": [1, 2], "wait": 5},'
                                   ' {"shot": "a"}]}\n')
        self.assertEqual(plan["moves"], 1)
        for bad in ("nothing", 'PLAN {"steps": [{"jump": 1}]}', 'PLAN {"steps": [{}]}'):
            with self.assertRaises(web_play.PlayError):
                web_play.parse_plan(bad)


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
        newgame.create("sort-game", "Sort Game", "sort", root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_gates_on_30_levels(self):
        out = []
        results = verify.verify("sort-game",
                                ["launch", "rules", "solvable", "difficulty", "size",
                                 "input", "onboarding", "readability"],
                           root=self.root, out=_Lines(out))
        self.assertEqual(set(results.values()), {"pass"}, "".join(out))

    def test_web_plan_solves_level_1(self):
        plan = web_play.make_plan("sort-game", root=self.root)
        taps = [s["tap"] for s in plan["steps"] if "tap" in s]
        self.assertEqual(len(taps), 1 + 2 * plan["moves"])
        self.assertTrue(all(0 < x < 390 and 0 < y < 844 for x, y in taps), taps)
        self.assertEqual([s["shot"] for s in plan["steps"] if "shot" in s],
                         ["menu", "level-start", "level-mid", "result"])

    def test_touch_play_wins_level_1(self):
        # Taps are touches (Godot adds an emulated mouse click to each); a tube that
        # counted both would select and deselect itself and level 1 would never be won.
        if not export_web.template_path().exists() or not has_playwright():
            if REQUIRED:
                raise AssertionError("web template or playwright missing")
            self.skipTest("web template or playwright missing")
        plan = web_play.make_plan("sort-game", root=self.root)
        out = export_web.export("sort-game", root=self.root)["out"]
        packed = [name for name, _ in size.pck_files(Path(out) / "index.pck")]
        self.assertFalse([n for n in packed if "tapowl_kit/bridge/" in n or "tapowl_kit/tests/" in n])
        self.assertTrue(any("tapowl_kit/flow/" in n for n in packed))
        result = web_play.play(out, plan, self.root / "play")
        self.assertEqual(web_play.problems(result, plan), [])
        self.assertIn("TAPOWL won level 1", result["marks"])

    def test_levels_dump(self):
        rows = levels.dump("sort-game", 12, root=self.root)
        self.assertEqual([r["level"] for r in rows], list(range(1, 13)))
        steps = [r["steps"] for r in rows]
        self.assertEqual(steps, sorted(steps))
        self.assertIn("| level | colors |", levels.table(rows))
        with self.assertRaises(levels.LevelsError):
            newgame.create("plain-game", "Plain", "blank", root=self.root)
            levels.dump("plain-game", 3, root=self.root)

    def test_random_and_idle_bots(self):
        random_run = playtest.run("sort-game", "random", episodes=10, level=3,
                                  max_steps=300, root=self.root)
        self.assertEqual(random_run["episodes"], 10)
        greedy = playtest.run("sort-game", "greedy", episodes=10, level=3,
                              max_steps=300, root=self.root)
        self.assertLess(greedy["avg_steps"], random_run["avg_steps"])
        idle = playtest.run("sort-game", "idle", episodes=3, max_steps=5, root=self.root)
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
