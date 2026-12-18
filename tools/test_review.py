# SPDX-License-Identifier: AGPL-3.0-or-later
"""Brief review (tools/review.py) and stage advance (tools/stage.py)."""
import io
import json
import tempfile
import unittest
from pathlib import Path

import manifest
import newgame
import review
import stage

GOOD = {"scores": {"clarity": 4, "theme": 4, "template_fit": 5, "hook": 4,
                   "monetization": 3, "scope": 4}, "note": "Clear and buildable."}


def fill_brief(game_dir):
    path = game_dir / "design" / "brief.md"
    text = path.read_text().replace("TODO: ", "")
    path.write_text(text)
    return text


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        self.game = newgame.create("brief-game", "Brief Game", "blank", root=self.root,
                                   today="2026-12-14")

    def tearDown(self):
        self.tmp.cleanup()

    def test_scaffold_has_brief_template(self):
        text = (self.game / "design" / "brief.md").read_text()
        self.assertIn("# Brief Game — brief", text)
        self.assertEqual(review.check(self.game), (False, "brief still has TODO"))

    def test_brief_problems(self):
        self.assertIn("brief misses sections: Feel", review.brief_problems(
            "## Pitch\n## Core loop\n## Theme\n## Level plan\n## Monetization\n## Risks\n"))
        self.assertIn("lines > 60", review.brief_problems("x\n" * 61)[0])

    def test_score_problems(self):
        self.assertEqual(review.score_problems(GOOD["scores"]), [])
        low = {**GOOD["scores"], "hook": 2}
        self.assertEqual(review.score_problems(low), ["below 3: hook"])
        weak = {c: 3 for c in review.CRITERIA}
        self.assertEqual(review.score_problems(weak), ["score 18/30 < 22"])
        self.assertIn("integers", review.score_problems({**weak, "scope": 6})[0])
        self.assertIn("misses criteria", review.score_problems({"clarity": 5})[0])

    def test_record_and_check(self):
        fill_brief(self.game)
        self.assertEqual(review.check(self.game)[1], "design/review.json missing (run the "
                         "reviewer, then review.py record)")
        rec = review.record(self.game, json.dumps(GOOD), today="2026-12-14")
        self.assertEqual(rec["total"], 24)
        self.assertEqual(review.check(self.game), (True, "review 24/30, brief complete"))
        brief = self.game / "design" / "brief.md"
        brief.write_text(brief.read_text() + "\nOne more line.\n")
        self.assertEqual(review.check(self.game)[1], "brief changed after the review; review again")
        with self.assertRaises(review.ReviewError):
            review.record(self.game, "not json")

    def test_advance_needs_passing_review(self):
        out = io.StringIO()
        with self.assertRaises(stage.StageError):
            stage.advance("brief-game", root=self.root, out=out)
        self.assertIn("FAIL brief brief-game", out.getvalue())
        fill_brief(self.game)
        review.record(self.game, {**GOOD, "scores": {**GOOD["scores"], "theme": 1}})
        with self.assertRaises(stage.StageError):
            stage.advance("brief-game", root=self.root, out=io.StringIO())
        review.record(self.game, GOOD)
        self.assertEqual(stage.advance("brief-game", root=self.root, today="2026-12-15",
                                       out=io.StringIO()), "greybox")
        data = manifest.load(self.game / "game.json")
        self.assertEqual((data["stage"], data["updated"]), ("greybox", "2026-12-15"))
        self.assertEqual(data["gates"], {"brief": "pass", "size": "pass"})
        self.assertIn("| brief | done |", (self.game / "STATUS.md").read_text())
        self.assertIn("| brief-game | blank | greybox |",
                      (self.root / "games" / "REGISTRY.md").read_text())

    def test_demo_is_manual(self):
        path = self.game / "game.json"
        data = json.loads(path.read_text())
        data["stage"] = "demo"
        path.write_text(json.dumps(data))
        with self.assertRaises(stage.StageError) as ctx:
            stage.advance("brief-game", root=self.root, out=io.StringIO())
        self.assertIn("user's decision", str(ctx.exception))


class TodoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        self.game = newgame.create("todo-game", "Todo Game", "blank", root=self.root,
                                   today="2026-12-18")

    def tearDown(self):
        self.tmp.cleanup()

    def test_runbook_has_every_stage(self):
        for name in manifest.STAGES[:manifest.STAGES.index("demo") + 1]:
            self.assertTrue(stage.checklist(name), name)
        with self.assertRaises(stage.StageError):
            stage.checklist("release")

    def test_todo_lists_failing_gates_without_changes(self):
        before = (self.game / "game.json").read_text()
        out = io.StringIO()
        failed = stage.todo("todo-game", root=self.root, out=out)
        self.assertEqual(failed, ["brief"])
        text = out.getvalue()
        self.assertIn("todo-game: stage brief", text)
        self.assertIn("design/brief.md", text)
        self.assertIn("still failing: brief", text)
        self.assertEqual((self.game / "game.json").read_text(), before)
        fill_brief(self.game)
        review.record(self.game, GOOD)
        self.assertEqual(stage.todo("todo-game", root=self.root, out=io.StringIO()), [])

    def test_release_needs_user_and_demo(self):
        with self.assertRaisesRegex(stage.StageError, "user's decision"):
            stage.release("todo-game", root=self.root)
        with self.assertRaisesRegex(stage.StageError, "only a demo game"):
            stage.release("todo-game", root=self.root, confirmed=True)
        self.assertEqual(manifest.load(self.game / "game.json")["stage"], "brief")

    def test_candidate_needs_user_and_demo(self):
        with self.assertRaisesRegex(stage.StageError, "user's choice"):
            stage.candidate("todo-game", root=self.root)
        with self.assertRaisesRegex(stage.StageError, "only demo or release"):
            stage.candidate("todo-game", root=self.root, confirmed=True)
        path = self.game / "game.json"
        data = json.loads(path.read_text())
        data["stage"] = "demo"
        path.write_text(json.dumps(data))
        stage.candidate("todo-game", root=self.root, confirmed=True, today="2026-12-19")
        data = manifest.load(path)
        self.assertEqual(data["release"], {"android_plugins": True})
        self.assertEqual(data["updated"], "2026-12-19")

    def test_todo_at_each_stage_checklist_only(self):
        path = self.game / "game.json"
        for name in ("greybox", "content", "polish", "verified", "demo"):
            data = json.loads(path.read_text())
            data["stage"] = name
            path.write_text(json.dumps(data))
            out = io.StringIO()
            self.assertEqual(stage.todo("todo-game", root=self.root, run_gates=False, out=out), [])
            self.assertIn(f"stage {name}", out.getvalue())
            self.assertIn("Gates:" if name != "demo" else "user's decision", out.getvalue())


if __name__ == "__main__":
    unittest.main()
