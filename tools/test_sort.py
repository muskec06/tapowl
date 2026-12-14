# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sort template: scaffold a sort game, run its rules tests, bots and gates headless."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

import godot
import newgame
import playtest
import verify

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "templates" / "sort" / "project" / "rules" / "levels.gd"


def hand_made_levels():
    return len(re.findall(r'^\t\{"capacity"', LEVELS.read_text(), re.M))


class ScaffoldTest(unittest.TestCase):
    def test_scaffold_sort(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "games").mkdir()
            game = newgame.create("sort-game", "Sort Game", "sort", root=root)
            data = json.loads((game / "game.json").read_text())
            self.assertEqual(data["template"], "sort")
            self.assertEqual(data["playtest"]["levels"], hand_made_levels())
            for rel in ("project/rules/rules.gd", "project/rules/solver.gd",
                        "project/rules/levels.gd", "tests/test_rules.gd"):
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
        newgame.create("sort-game", "Sort Game", "sort", root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_greybox_gates(self):
        out = []
        results = verify.verify("sort-game", ["launch", "rules", "solvable", "size"],
                           root=self.root, out=_Lines(out))
        self.assertEqual(set(results.values()), {"pass"}, "".join(out))

    def test_greedy_wins_every_hand_made_level(self):
        for level in range(1, hand_made_levels() + 1):
            run = playtest.run("sort-game", "greedy", episodes=5, level=level,
                               max_steps=200, root=self.root)
            self.assertEqual(run["wins"], 5, (level, run))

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
