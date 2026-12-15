# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/font.py and the kit font record (D-045)."""

import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets  # noqa: E402
import font  # noqa: E402


class RecordTest(unittest.TestCase):
    def setUp(self):
        self.record = font.load_record()

    def test_record_matches_file(self):
        data = font.font_path(self.record).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.record["sha256"])
        self.assertLess(len(data), 64 * 1024)

    def test_license_is_allowed_and_shipped(self):
        self.assertIn(self.record["license"], assets.LICENSES)
        text = (font.FONTS / self.record["license_file"]).read_text()
        self.assertIn("SIL Open Font License, Version 1.1", text)
        for key in ("family", "source", "source_sha256", "weight", "ranges", "tool"):
            self.assertTrue(self.record[key], key)

    def test_cmap_covers_ranges(self):
        points = font.cmap(font.font_path(self.record))
        self.assertTrue(set("AZaz09ĞğİıŞşÇçÖöÜü.,!?%").issubset({chr(p) for p in points}))
        wanted = font.unicodes(self.record["ranges"]) - {0x00AD}  # soft hyphen may be dropped
        self.assertLessEqual(len(wanted - points), 2, sorted(map(hex, wanted - points)))

    def test_kit_translations_have_glyphs(self):
        self.assertEqual(font.main(["check"]), 0)


class HelpersTest(unittest.TestCase):
    def test_unicodes(self):
        self.assertEqual(font.unicodes(["0041-0043", "011E"]), {0x41, 0x42, 0x43, 0x11E})

    def test_missing(self):
        points = {ord(c) for c in "abc"}
        self.assertEqual(font.missing(["a b\n", "c→d"], points), ["d", "→"])
        self.assertEqual(font.missing(["abc"], points), [])

    def test_check_project_flags_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            fonts = project / "addons" / "tapowl_kit" / "ui" / "fonts"
            fonts.mkdir(parents=True)
            (fonts / "fonts.json").write_text(json.dumps(font.load_record()))
            (fonts / "nunito.ttf").write_bytes(font.font_path().read_bytes())
            (project / "i18n").mkdir()
            (project / "i18n" / "en.po").write_text('msgid "A"\nmsgstr "Go → on"\n')
            (project / "i18n" / "tr.po").write_text('msgid "A"\nmsgstr "Gİt"\n')
            self.assertEqual(font.check_project(project, ["en", "tr"]), {"en": ["→"]})


@unittest.skipUnless(importlib.util.find_spec("fontTools"), "fonttools not installed")
class BuildTest(unittest.TestCase):
    def test_build_rejects_other_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            record = Path(tmp) / "fonts.json"
            record.write_text(json.dumps(font.load_record()))
            other = Path(tmp) / "other.ttf"
            other.write_bytes(b"not the source")
            with self.assertRaises(SystemExit):
                font.build(other, record)


if __name__ == "__main__":
    unittest.main()
