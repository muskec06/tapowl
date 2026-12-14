# SPDX-License-Identifier: AGPL-3.0-or-later
"""Store listing and screenshot checks (tools/store.py) and the store gate."""
import io
import json
import struct
import tempfile
import unittest
from pathlib import Path

import newgame
import store
import verify


def fake_jpeg(path, width, height):
    """Smallest byte string with a JPEG start and an SOF0 size marker."""
    sof = b"\xff\xc0" + struct.pack(">HBHHB", 11, 8, height, width, 1) + b"\x01\x11\x00"
    path.write_bytes(b"\xff\xd8" + b"\xff\xe0" + struct.pack(">H", 4) + b"JF" + sof + b"\xff\xd9")


def good_listing():
    return {"schema": 1, "locales": {
        loc: {"title": "Tide Test", "short": "Sort things calmly.", "full": "A calm puzzle."}
        for loc in ("en", "tr")}}


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        self.game = newgame.create("store-game", "Store Game", "blank", root=self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, listing, shots=4, size=(1080, 1920)):
        (self.game / "store" / "listing.json").write_text(json.dumps(listing))
        folder = self.game / "store" / "screenshots"
        folder.mkdir(parents=True, exist_ok=True)
        for n in range(shots):
            fake_jpeg(folder / f"{n:02d}.jpg", *size)

    def gate(self):
        out = io.StringIO()
        return verify.verify("store-game", ["store"], root=self.root, out=out)["store"], out.getvalue()

    def test_scaffold_has_listing_template(self):
        listing = json.loads((self.game / "store" / "listing.json").read_text())
        self.assertEqual(listing["locales"]["en"]["title"], "Store Game")
        self.assertIn("en short still has a placeholder",
                      store.listing_problems(listing, ["en", "tr"]))
        self.assertFalse(store.init(self.game, "Store Game"))

    def test_jpeg_size(self):
        path = self.game / "x.jpg"
        fake_jpeg(path, 1080, 1920)
        self.assertEqual(store.jpeg_size(path), (1080, 1920))
        path.write_bytes(b"PNG")
        with self.assertRaises(store.StoreError):
            store.jpeg_size(path)

    def test_gate_passes_with_listing_and_shots(self):
        self.write(good_listing())
        result, out = self.gate()
        self.assertEqual(result, "pass", out)
        self.assertIn("listing in en, tr; 4 screenshots", out)

    def test_gate_fails_on_long_title(self):
        listing = good_listing()
        listing["locales"]["tr"]["title"] = "Çok uzun bir oyun adı buraya sığmaz"
        self.write(listing)
        result, out = self.gate()
        self.assertEqual(result, "fail", out)
        self.assertIn("tr title has 35 characters > 30", out)

    def test_gate_fails_on_screenshots(self):
        self.write(good_listing(), shots=2)
        self.assertIn("2 screenshots", self.gate()[1])
        self.write(good_listing(), shots=4, size=(720, 1280))
        self.assertIn("need ≥ 1080 px", self.gate()[1])
        self.write(good_listing(), shots=4, size=(1080, 2400))
        self.assertIn("ratio ≤ 2:1", self.gate()[1])

    def test_missing_locale(self):
        listing = good_listing()
        del listing["locales"]["tr"]
        self.assertEqual(store.listing_problems(listing, ["en", "tr"]), ["listing misses locale tr"])


if __name__ == "__main__":
    unittest.main()
