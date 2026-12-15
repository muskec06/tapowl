# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/assets.py (asset manifest gate)."""
import json
import struct
import tempfile
import unittest
from pathlib import Path

import assets
import manifest
import newgame
import verify


def entry(path, kind="image", license="AGPL-3.0-or-later", **extra):
    return {"path": path, "kind": kind, "source": "authored for a test", "license": license,
            **extra}


class AssetsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.game = Path(self.tmp.name)
        (self.game / "project" / "art").mkdir(parents=True)
        (self.game / "project" / "art" / "a.svg").write_text('<svg viewBox="0 0 1 1"/>')
        (self.game / "project" / "addons" / "kit").mkdir(parents=True)
        (self.game / "project" / "addons" / "kit" / "k.png").write_bytes(b"kit")
        (self.game / "project" / ".godot").mkdir()
        (self.game / "project" / ".godot" / "cache.png").write_bytes(b"x")
        self.write([entry("synth:tap", "sfx"), entry("project/art/a.svg")])

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, entries):
        (self.game / "assets.json").write_text(json.dumps({"schema": 1, "assets": entries}))

    def test_checksums_fixed_then_pass(self):
        self.assertEqual(assets.check(self.game),
                         ["project/art/a.svg: sha256 missing or stale (assets.py --fix-checksums)"])
        self.assertEqual(assets.fix_checksums(self.game), ["project/art/a.svg"])
        self.assertEqual(assets.check(self.game), [])
        self.assertEqual(assets.gate(self.game), (True, "2 assets (1 files), licenses ok"))
        (self.game / "project" / "art" / "a.svg").write_text('<svg viewBox="0 0 2 2"/>')
        self.assertIn("stale", assets.check(self.game)[0])

    def test_unlisted_and_missing_files(self):
        assets.fix_checksums(self.game)
        (self.game / "project" / "beep.ogg").write_bytes(b"ogg")
        (self.game / "project" / "art" / "a.svg").unlink()
        problems = assets.check(self.game)
        self.assertIn("project/art/a.svg: file missing", problems)
        self.assertIn("project/beep.ogg: not listed in assets.json", problems)
        self.assertEqual(len(problems), 2)  # addons/ and .godot/ are not scanned

    def test_bad_entries(self):
        (self.game / "f.ttf").write_bytes(b"f")
        self.write([entry("synth:Tap!", "sfx"), entry("synth:tap", "image"),
                    entry("project/art/a.svg", "font"), entry("project/art/a.svg"),
                    entry("f.ttf", "font"), entry("project/x.png", license="CC-BY-NC-4.0"),
                    {"path": "project/y.png", "kind": "art", "source": " ", "license": "MIT",
                     "extra": 1}, "nope"])
        text = "\n".join(assets.check(self.game))
        for part in ("synth entries are sfx", ".svg is not a font file", "listed twice",
                     "f.ttf: path must be under project/", "'CC-BY-NC-4.0' not in the allowlist",
                     "project/y.png: unknown field extra", "kind must be one of",
                     "source missing", "assets[7] is not an object"):
            self.assertIn(part, text)

    def test_image_rules(self):
        art = self.game / "project" / "art"
        png = b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + struct.pack(">II", 4096, 16) + b"\0" * 8
        (art / "big.png").write_bytes(png)
        webp = b"RIFF\0\0\0\0WEBPVP8X" + b"\0" * 8 + (99).to_bytes(3, "little") + (9).to_bytes(3, "little")
        (art / "w.webp").write_bytes(webp)
        jpg = b"\xff\xd8\xff\xe0\0\x04ab\xff\xc0\0\x11\x08" + struct.pack(">HH", 30, 40) + b"\0" * 8
        (art / "j.jpg").write_bytes(jpg)
        (art / "a.svg").write_text('<svg viewBox="0 0 1 1"><script>x</script></svg>')
        (art / "a.svg.import").write_text("[params]\ncompress/mode=2\nmipmaps/generate=true\n")
        self.assertEqual(assets.image_size(art / "big.png"), (4096, 16))
        self.assertEqual(assets.image_size(art / "w.webp"), (100, 10))
        self.assertEqual(assets.image_size(art / "j.jpg"), (40, 30))
        self.write([entry("project/art/a.svg"), entry("project/art/big.png"),
                    entry("project/art/w.webp"), entry("project/art/j.jpg")])
        assets.fix_checksums(self.game)
        text = "\n".join(assets.check(self.game))
        self.assertIn("big.png: 4096x16 px > 2048 px", text)
        self.assertIn("a.svg: external reference or script", text)
        self.assertIn("a.svg: import compress/mode must be 0", text)
        self.assertIn("a.svg: import mipmaps/generate must be false", text)
        self.assertNotIn("w.webp", text)
        self.assertNotIn("j.jpg", text)
        (art / "w.webp").write_bytes(b"RIFFxxxxWEBPVP8Z")
        self.assertIn("w.webp: unreadable image header", "\n".join(assets.check(self.game)))

    def test_schema(self):
        (self.game / "assets.json").write_text('{"schema": 2, "assets": []}')
        self.assertIn("schema 1", assets.check(self.game)[0])
        (self.game / "assets.json").write_text("{")
        self.assertIn("unreadable", assets.check(self.game)[0])


class ScaffoldTest(unittest.TestCase):
    def test_new_games_pass_and_gate_is_registered(self):
        self.assertIn("assets", manifest.GATES)
        self.assertIn("assets", verify.STAGE_GATES["content"])
        self.assertNotIn("assets", verify.STAGE_GATES["greybox"])
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "games").mkdir()
            for template in ("blank", "sort"):
                game = newgame.create(f"a-{template}", "A", template, root=tmp)
                self.assertEqual(assets.check(game), [], template)


if __name__ == "__main__":
    unittest.main()
