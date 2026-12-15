# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/providers and tools/asset_add.py."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import asset_add
import assets
import audio
import godot
import newgame
import providers
from providers import authored_svg, synth

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
GOOD_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><circle r="2"/></svg>'


class SvgCheckTest(unittest.TestCase):
    def test_check_svg(self):
        self.assertEqual(authored_svg.check_svg(GOOD_SVG), [])
        self.assertIn("no viewBox", authored_svg.check_svg("<svg/>"))
        self.assertIn("root element is not <svg>", authored_svg.check_svg('<g viewBox="0 0 1 1"/>'))
        self.assertIn("not valid XML", authored_svg.check_svg("<svg")[0])
        for bad in ('<image href="http://x/a.png"/>', "<script>1</script>",
                    '<rect style="fill:url(http://x)"/>'):
            text = GOOD_SVG.replace("<circle", bad + "<circle")
            self.assertIn("external reference or script", authored_svg.check_svg(text)[0], bad)
        inner = GOOD_SVG.replace("<circle", '<use href="#a"/><rect fill="url(#g)"/><circle')
        self.assertEqual(authored_svg.check_svg(inner), [])
        big = GOOD_SVG.replace("<circle", "<!--" + "x" * authored_svg.MAX_BYTES + "--><circle")
        self.assertIn("larger than 64 KB", authored_svg.check_svg(big))

    def test_registry_and_presets(self):
        self.assertEqual(sorted(providers.registry()), ["authored-svg", "fake", "synth"])
        with self.assertRaises(providers.ProviderError):
            providers.get("nope")
        self.assertEqual(synth.presets()[:4], ["tap", "pop", "success", "fail"])


class AddTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        self.game = newgame.create("add-game", "Add", "blank", root=self.root)
        self.svg = self.root / "Leaf.svg"
        self.svg.write_text(GOOD_SVG)

    def tearDown(self):
        self.tmp.cleanup()

    def test_authored_svg(self):
        with self.assertRaises(asset_add.AddError):  # name from "Leaf" is not lowercase
            asset_add.add("add-game", "authored-svg", str(self.svg), root=self.root)
        entry = asset_add.add("add-game", "authored-svg", str(self.svg), name="leaf",
                              root=self.root)
        self.assertEqual(entry["path"], "project/art/leaf.svg")
        self.assertEqual(entry["license"], "AGPL-3.0-or-later")
        self.assertEqual((self.game / entry["path"]).read_text(), GOOD_SVG)
        self.assertEqual(assets.check(self.game), [])
        with self.assertRaises(asset_add.AddError):
            asset_add.add("add-game", "authored-svg", str(self.svg), name="leaf", root=self.root)
        self.svg.write_text(GOOD_SVG.replace('r="2"', 'r="1"'))
        asset_add.add("add-game", "authored-svg", str(self.svg), name="leaf", replace=True,
                      root=self.root)
        listed = [e for e in assets.load(self.game)["assets"] if e["path"] == entry["path"]]
        self.assertEqual(len(listed), 1)
        self.assertEqual(assets.check(self.game), [])

    def test_bad_svg_and_unknown_game(self):
        self.svg.write_text("<svg/>")
        with self.assertRaises(providers.ProviderError):
            asset_add.add("add-game", "authored-svg", str(self.svg), name="leaf", root=self.root)
        with self.assertRaises(asset_add.AddError):
            asset_add.add("no-game", "authored-svg", str(self.svg), name="leaf", root=self.root)

    def test_key_provider(self):
        with mock.patch.dict(os.environ, {"TAPOWL_FAKE_PROVIDER_KEY": ""}):
            with self.assertRaisesRegex(asset_add.AddError, "not available"):
                asset_add.add("add-game", "fake", "a red tile", name="tile", root=self.root)
        with mock.patch.dict(os.environ, {"TAPOWL_FAKE_PROVIDER_KEY": "dummy"}):
            with self.assertRaisesRegex(asset_add.AddError, "not in design/style.json: #5f3e8c"):
                asset_add.add("add-game", "fake", "a red tile", name="tile", root=self.root)
            self.assertFalse((self.game / "project" / "art" / "tile.svg").exists())
            sheet = json.loads((self.game / "design" / "style.json").read_text())
            sheet["colors"]["tile"] = "#5f3e8c"
            (self.game / "design" / "style.json").write_text(json.dumps(sheet))
            entry = asset_add.add("add-game", "fake", "a red tile", name="tile", root=self.root)
        self.assertEqual(entry["license"], "CC0-1.0")
        self.assertEqual(json.loads((self.game / "assets.json").read_text())["assets"][-1], entry)
        self.assertEqual(assets.check(self.game), [])

    @unittest.skipUnless((godot.binary_path().exists() and audio.tools_ready()) or REQUIRED,
                         "Godot or ffmpeg missing")
    def test_synth_render(self):
        entry = asset_add.add("add-game", "synth", "pop", root=self.root)
        ogg = (self.game / entry["path"]).read_bytes()
        self.assertEqual(entry["path"], "project/audio/pop.ogg")
        self.assertEqual(ogg[:4], b"OggS")
        self.assertEqual(audio.check(self.game / entry["path"]), [])
        self.assertEqual(assets.check(self.game), [])
        with self.assertRaises(providers.ProviderError):
            asset_add.add("add-game", "synth", "boom", root=self.root)


if __name__ == "__main__":
    unittest.main()
