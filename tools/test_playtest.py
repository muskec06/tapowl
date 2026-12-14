# SPDX-License-Identifier: AGPL-3.0-or-later
import os
import tempfile
import unittest
from pathlib import Path

import godot
import newgame
import playtest

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"


class ParseTest(unittest.TestCase):
    def test_parse_line(self):
        text = 'Godot Engine\nPLAYTEST {"bot":"idle","episodes":2,"wins":0}\n'
        self.assertEqual(playtest.parse(text), {"bot": "idle", "episodes": 2, "wins": 0})

    def test_parse_rejects_errors_and_missing_line(self):
        with self.assertRaisesRegex(playtest.PlaytestError, "SCRIPT ERROR"):
            playtest.parse('SCRIPT ERROR: x\nPLAYTEST {}\n')
        with self.assertRaisesRegex(playtest.PlaytestError, "got 0"):
            playtest.parse("nothing\n")

    def test_unknown_bot(self):
        with self.assertRaises(playtest.PlaytestError):
            playtest.run("any", "smart")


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
        newgame.create("bot-game", "Bot Game", "blank", root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def play(self, bot, **kw):
        kw.setdefault("episodes", 40)
        return playtest.run("bot-game", bot, root=self.root, **kw)

    def test_bots_on_blank(self):
        random_run = self.play("random")
        self.assertEqual(set(random_run), {"bot", "episodes", "wins", "avg_steps", "timeouts", "trace"})
        self.assertEqual(random_run["episodes"], 40)
        self.assertTrue(0 < random_run["wins"] < 40, random_run)
        self.assertEqual(self.play("greedy")["wins"], 40)
        idle = self.play("idle", max_steps=7)
        self.assertEqual((idle["wins"], idle["timeouts"], idle["avg_steps"]), (0, 40, 7))

    def test_same_seed_same_result(self):
        first = self.play("random", seed=5, level=2)
        self.assertEqual(first, self.play("random", seed=5, level=2))
        self.assertNotEqual(first, self.play("random", seed=6, level=2, episodes=40))


if __name__ == "__main__":
    unittest.main()
