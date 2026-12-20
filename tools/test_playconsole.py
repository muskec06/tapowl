# SPDX-License-Identifier: AGPL-3.0-or-later
"""Play icon, feature graphic and the Play Console packet (phase-7/08a); no Godot needed."""

import json
import shutil
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

import playconsole
import store

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "games" / "patchwork"


def png(path, w, h, color=2):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, color, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IEND", b""))


class GraphicsTest(unittest.TestCase):
    def test_patchwork_graphics_pass(self):
        self.assertEqual(store.graphics_problems(GAME), [])
        self.assertEqual(store.png_info(GAME / "store" / "icon-512.png")[:2], (512, 512))
        self.assertIn(store.png_info(GAME / "store" / "feature-1024x500.png")[2], (0, 2))

    def test_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            (game / "project").mkdir()
            (game / "store").mkdir()
            (game / "project" / "icon.svg").write_text("<svg><!-- Placeholder app icon --></svg>")
            self.assertIn("placeholder", store.graphics_problems(game)[0])
            (game / "project" / "icon.svg").write_text("<svg/>")
            self.assertIn("graphics.json missing", store.graphics_problems(game)[0])
            (game / "store" / "feature.svg").write_text("<svg/>")
            record = {n: {"source": s, "sha256": store._sha(game / s)}
                      for n, (s, _, _) in store.GRAPHICS.items()}
            (game / "store" / "graphics.json").write_text(json.dumps(record))
            png(game / "store" / "icon-512.png", 512, 512, 6)
            png(game / "store" / "feature-1024x500.png", 1024, 500, 6)
            self.assertEqual(len(store.graphics_problems(game)), 1)
            self.assertIn("alpha", store.graphics_problems(game)[0])
            png(game / "store" / "feature-1024x500.png", 1000, 500, 2)
            self.assertIn("1000x500", store.graphics_problems(game)[0])
            png(game / "store" / "feature-1024x500.png", 1024, 500, 2)
            self.assertEqual(store.graphics_problems(game), [])
            (game / "store" / "feature.svg").write_text("<svg><rect/></svg>")
            self.assertIn("older than store/feature.svg", store.graphics_problems(game)[0])

    def test_candidate_gate(self):
        ok, reason = store.check(GAME, ["en", "tr"], candidate=True)
        self.assertTrue(ok, reason)
        self.assertIn("feature graphic", reason)


class ConsoleTest(unittest.TestCase):
    def test_packet_matches_build(self):
        self.assertIsNone(playconsole.stale("patchwork"))
        text = (GAME / "store" / "console.md").read_text()
        listing = json.loads((GAME / "store" / "listing.json").read_text())["locales"]
        self.assertIn(listing["tr"]["short"], text)
        self.assertIn("https://muskec06.github.io/tapowl/patchwork/privacy/", text)
        self.assertIn("`remove_ads` (non-consumable)", text)
        self.assertIn("com.tapowl.patchwork", text)
        self.assertIn("Google Mobile Ads SDK", text)

    def test_stale_when_listing_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(GAME, root / "games" / "patchwork",
                            ignore=shutil.ignore_patterns("project", "build"))
            (root / "docs").mkdir()
            shutil.copy(ROOT / "docs" / "publisher.json", root / "docs")
            self.assertIsNone(playconsole.stale("patchwork", root))
            path = root / "games" / "patchwork" / "store" / "listing.json"
            data = json.loads(path.read_text())
            data["locales"]["en"]["short"] = "Changed."
            path.write_text(json.dumps(data))
            self.assertIn("out of date", playconsole.stale("patchwork", root))


if __name__ == "__main__":
    unittest.main()
