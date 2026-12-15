# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/style.py (style sheet, palette and contrast checks)."""
import json
import tempfile
import unittest
from pathlib import Path

import assets
import style
import verify

ROOT = Path(__file__).resolve().parent.parent


class StyleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.game = Path(self.tmp.name)
        (self.game / "design").mkdir()
        (self.game / "project" / "ui").mkdir(parents=True)
        (self.game / "project" / "ui" / "palette.json").write_text(
            json.dumps({"background": "#000000", "text": "#ffffff", "note": "x"}))
        (self.game / "project" / "ui" / "items.json").write_text(
            json.dumps({"colors": ["#ff0000", "#222222"], "hidden": "#808080"}))
        self.svg = self.game / "project" / "a.svg"
        self.svg.write_text('<svg viewBox="0 0 1 1"><path fill="#FFF" stroke="#123456"/></svg>')

    def tearDown(self):
        self.tmp.cleanup()

    def sheet(self, **extra):
        data = {"schema": 1, "colors": {"ink": "#123456"}, **extra}
        (self.game / "design" / "style.json").write_text(json.dumps(data))

    def test_helpers(self):
        self.assertEqual(style.normalize("#AbC"), "aabbcc")
        self.assertAlmostEqual(style.contrast("#000", "ffffff"), 21.0)
        self.assertEqual(verify.contrast, style.contrast)
        self.assertEqual(style.svg_colors('<g fill="rgb(1,2,3)" stroke="#000"/>'), ({"000000"}, True))

    def test_required_and_schema(self):
        self.assertEqual(style.check(self.game), [])
        self.assertIn("missing", style.check(self.game, required=True)[0])
        (self.game / "design" / "style.json").write_text("{")
        self.assertIn("schema 1", style.check(self.game)[0])
        self.sheet(colors_extra=1)
        self.assertIn("unknown field colors_extra", style.check(self.game)[0])

    def test_palette(self):
        self.sheet()
        self.assertEqual(style.check(self.game, svgs=[self.svg]), [])  # #fff from the UI palette
        self.svg.write_text('<svg viewBox="0 0 1 1"><path fill="#abcdef"/><g fill="hsl(1,2%,3%)"/></svg>')
        problems = style.check(self.game, svgs=[self.svg])
        self.assertIn("project/a.svg: colors not in design/style.json: #abcdef", problems)
        self.assertIn("rgb()/hsl()", problems[1])

    def test_contrast_pairs(self):
        self.sheet(contrast=[{"fg": "ink", "bg": "items", "min": 3.0},
                             {"fg": "hidden", "bg": "#808080"}, {"fg": "nope", "bg": "ink"}])
        problems = style.check(self.game)
        self.assertEqual(len(problems), 3)
        self.assertTrue(any("#808080 on #808080 is 1.00 < 3.0" in p for p in problems))
        self.assertTrue(any("nope on ink: unknown color name" in p for p in problems))
        self.assertFalse(any("on #ff0000" in p for p in problems))  # 4.0 >= 3.0
        self.assertTrue(any("on #222222" in p for p in problems))

    def test_tide_pools_style(self):
        game = ROOT / "games" / "tide-pools"
        svgs = sorted((game / "project" / "art").glob("*.svg")) + [game / "project" / "icon.svg"]
        self.assertEqual(style.check(game, required=True, svgs=svgs), [])
        self.assertEqual(assets.check(game), [])


if __name__ == "__main__":
    unittest.main()
