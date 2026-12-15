# SPDX-License-Identifier: AGPL-3.0-or-later
"""size.py: pack directory, web and Android reports, size block, budgets, record."""
import datetime
import json
import shutil
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

import manifest
import size

ROOT = Path(__file__).resolve().parent.parent


def fake_pck(path, files):
    """A format-3 Godot pack with a directory of (name, data) entries."""
    body, entries = b"", []
    for name, data in files:
        entries.append((name, len(body), len(data)))
        body += data
    header_len = 112
    directory = struct.pack("<I", len(files))
    for name, offset, n in entries:
        raw = name.encode() + b"\0" * (-len(name) % 4 or 4)
        directory += struct.pack("<I", len(raw)) + raw + struct.pack("<QQ", offset, n)
        directory += b"\0" * 16 + struct.pack("<I", 0)
    header = b"GDPC" + struct.pack("<IIIII", 3, 4, 8, 0, 2) + struct.pack("<Q", header_len)
    header += struct.pack("<Q", header_len + len(body))
    header += b"\0" * (header_len - len(header))
    Path(path).write_bytes(header + body + directory)


class SizeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pck_and_web(self):
        fake_pck(self.dir / "index.pck", [("a.gdc", b"x" * 10), ("big.ctex", b"y" * 300)])
        self.assertEqual(size.pck_files(self.dir / "index.pck"), [("big.ctex", 300), ("a.gdc", 10)])
        (self.dir / "index.wasm").write_bytes(b"\0" * 100000)
        report = size.web_report(self.dir)
        self.assertEqual(report["files"]["index.wasm"], 100000)
        self.assertLess(report["download"], report["total"])
        self.assertEqual(report["pack_top"][0][0], "big.ctex")
        (self.dir / "bad.pck").write_bytes(b"nope")
        with self.assertRaises(size.SizeError):
            size.pck_files(self.dir / "bad.pck")

    def test_android_report_and_block(self):
        apk = self.dir / "g.apk"
        with zipfile.ZipFile(apk, "w") as z:
            z.writestr("lib/arm64-v8a/libgodot_android.so", b"\0" * 5000)
            z.writestr("AndroidManifest.xml", b"m")
        (self.dir / "apk.json").write_text(json.dumps([
            {"id": "g", "apk": "/elsewhere/g.apk", "bytes": 900, "abis": ["arm64-v8a"]}]))
        (self.dir / "aab.json").write_text(json.dumps([
            {"id": "g", "apk": "/x/g.aab", "bytes": 800, "format": "aab", "abis": ["arm64-v8a"],
             "download": {"arm64-v8a": 30 * size.MB, "armeabi-v7a": 31 * size.MB}}]))
        android = size.android_report([self.dir / "apk.json", self.dir / "aab.json"], "g")
        self.assertEqual(android["apk"], 900)
        self.assertIn("arm64-v8a", android["apk_libs"])  # found next to sizes.json
        block = size.size_block({"total": 5, "download": 9 * size.MB}, android,
                                today=datetime.date(2026, 12, 15))
        self.assertEqual(block["android_download"], 31 * size.MB)
        self.assertEqual(block["measured"], "2026-12-15")
        warnings = size.budget_warnings(block)
        self.assertEqual(len(warnings), 2)
        self.assertIn("web download 9.0 MB > 8 MB", warnings[0])
        self.assertIn("| g |", size.markdown([("g", block)]))

    def test_record_merges_and_validates(self):
        game = self.dir / "tide-pools"
        game.mkdir()
        shutil.copy(ROOT / "games" / "tide-pools" / "game.json", game / "game.json")
        size.record(game, {"measured": "2026-12-15", "web_download": 7})
        size.record(game, {"measured": "2026-12-15", "apk": 9})
        data = json.loads((game / "game.json").read_text())
        self.assertEqual((data["size"]["web_download"], data["size"]["apk"]), (7, 9))
        self.assertEqual(manifest.validate(data), [])
        with self.assertRaises(size.SizeError):
            size.record(game, {"apk": -1})
        data["size"] = {"nope": 1}
        self.assertTrue(manifest.validate(data))


    def test_audio_bytes(self):
        game = self.dir / "g"
        (game / "project" / "audio").mkdir(parents=True)
        (game / "project" / "audio" / "a.ogg").write_bytes(b"x" * 10)
        (game / "project" / "i.svg").write_bytes(b"x" * 99)
        (game / "assets.json").write_text(json.dumps({"schema": 1, "assets": [
            {"path": "project/audio/a.ogg", "kind": "sfx"}, {"path": "synth:tap", "kind": "sfx"},
            {"path": "project/i.svg", "kind": "image"}]}))
        self.assertEqual(size.audio_bytes(game), 10)
        self.assertEqual(size.audio_bytes(self.dir / "none"), 0)
        self.assertEqual(size.size_block(audio=10, today=datetime.date(2026, 1, 2)),
                         {"measured": "2026-01-02", "audio": 10})


if __name__ == "__main__":
    unittest.main()
