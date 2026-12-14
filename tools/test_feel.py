# SPDX-License-Identifier: AGPL-3.0-or-later
"""Feel checklist review (tools/feel.py) and the feel gate."""
import io
import json
import tempfile
import unittest
from pathlib import Path

import feel
import newgame
import verify


def answer(**overrides):
    items = {k: {"ok": True, "note": "seen"} for k in feel.checklist()}
    items.update({k: {"ok": v, "note": "x"} for k, v in overrides.items()})
    return {"items": items}


class FeelTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        self.game = newgame.create("feel-game", "Feel Game", "sort", root=self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def gate(self):
        out = io.StringIO()
        return verify.verify("feel-game", ["feel"], root=self.root, out=out)["feel"], out.getvalue()

    def test_checklist(self):
        items = feel.checklist()
        self.assertGreaterEqual(len(items), 10)
        self.assertTrue(items["press_feedback"]["required"])
        self.assertFalse(items["haptics"]["required"])

    def test_events_lists_kit_calls(self):
        text = feel.events(self.game)
        self.assertIn("level.gd", text)
        self.assertIn("Feel.pop", text)
        self.assertIn("Audio.play", text)

    def test_gate_passes_with_review_and_fails_without(self):
        self.assertEqual(self.gate()[0], "fail")
        feel.record(self.game, json.dumps(answer(haptics=False)), today="2026-12-14")
        result, out = self.gate()
        self.assertEqual(result, "pass", out)
        self.assertIn("12/13 yes", out)

    def test_gate_fails_on_missing_or_failed_item(self):
        partial = answer()
        del partial["items"]["shape_coding"]
        feel.record(self.game, partial)
        self.assertIn("misses: shape_coding", feel.check(self.game)[1])
        feel.record(self.game, answer(win_celebration=False))
        self.assertIn("not met: win_celebration", feel.check(self.game)[1])
        bad = answer()
        bad["items"]["glanceable"] = {"ok": "yes"}
        feel.record(self.game, bad)
        self.assertIn("ok true/false: glanceable", feel.check(self.game)[1])
        with self.assertRaises(feel.FeelError):
            feel.record(self.game, "[1, 2]")

    def test_review_goes_stale_when_project_changes(self):
        feel.record(self.game, answer())
        self.assertTrue(feel.check(self.game)[0])
        (self.game / "project" / "x.uid").write_text("generated")  # ignored
        self.assertTrue(feel.check(self.game)[0])
        level = self.game / "project" / "scenes" / "level.gd"
        level.write_text(level.read_text() + "\n# changed\n")
        self.assertEqual(feel.check(self.game)[1], "project/ changed after the feel review; "
                         "review again")


if __name__ == "__main__":
    unittest.main()
