# SPDX-License-Identifier: AGPL-3.0-or-later
import os
import re
import tempfile
import unittest
from pathlib import Path

import audio
import godot
import kit_sync
import newgame
import test_audio

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
PROJECT = """config_version=5

[application]

config/name="x"

[autoload]

Mine="*res://mine.gd"
Old="*res://addons/tapowl_kit/old.gd"

[display]

window/size/viewport_width=720
"""


class KitFilesTest(unittest.TestCase):
    def test_version_matches_script(self):
        script = (kit_sync.KIT / "tapowl_kit.gd").read_text()
        self.assertIn(f'const VERSION := "{kit_sync.kit_version()}"', script)

    def test_autoload_paths_exist(self):
        for name, path in kit_sync.kit_autoloads():
            rel = path.replace(kit_sync.KIT_PREFIX, "")
            self.assertTrue((kit_sync.KIT / rel).exists(), name)

    def test_every_kit_script_has_license_header(self):
        for path in kit_sync.KIT.rglob("*.gd"):
            first = path.read_text().splitlines()[0]
            self.assertEqual(first, "# SPDX-License-Identifier: AGPL-3.0-or-later", path)


class AutoloadTest(unittest.TestCase):
    def test_ensure_autoloads(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project.godot"
            project.write_text(PROJECT)
            wanted = [("Save", "res://addons/tapowl_kit/save/save.gd"),
                      ("Flow", "res://addons/tapowl_kit/flow/flow.gd")]
            self.assertEqual(kit_sync.ensure_autoloads(project, wanted),
                             ["autoload Save", "autoload Flow"])
            text = project.read_text()
            section = re.search(r"\[autoload\]\n\n(.*?)\n\n", text, re.S).group(1).splitlines()
            self.assertEqual(section, ['Save="*res://addons/tapowl_kit/save/save.gd"',
                                       'Flow="*res://addons/tapowl_kit/flow/flow.gd"',
                                       'Mine="*res://mine.gd"'])
            self.assertIn("[display]\n\nwindow/size/viewport_width=720", text)
            self.assertEqual(kit_sync.ensure_autoloads(project, wanted), [])

    def test_section_added_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project.godot"
            project.write_text('config_version=5\n\n[application]\n\nconfig/name="x"\n')
            kit_sync.ensure_autoloads(project, [("Flow", "res://addons/tapowl_kit/flow/flow.gd")])
            self.assertTrue(project.read_text().endswith(
                '[autoload]\n\nFlow="*res://addons/tapowl_kit/flow/flow.gd"\n'))


class ExportFilterTest(unittest.TestCase):
    def test_export_filter_merges(self):
        with tempfile.TemporaryDirectory() as tmp:
            presets = Path(tmp) / "export_presets.cfg"
            presets.write_text('[preset.0]\nexclude_filter=""\n[preset.1]\nexclude_filter="*.txt"\n')
            self.assertEqual(kit_sync.ensure_export_filter(presets), ["export filter"])
            kit = ", ".join(kit_sync.EXPORT_EXCLUDE)
            self.assertEqual(presets.read_text(), f'[preset.0]\nexclude_filter="{kit}"\n'
                             f'[preset.1]\nexclude_filter="*.txt, {kit}"\n')
            self.assertEqual(kit_sync.ensure_export_filter(presets), [])


class KitHeadlessTest(unittest.TestCase):
    def test_kit_tests_in_scaffolded_game(self):
        if not godot.binary_path().exists():
            if REQUIRED:
                self.fail(f"Godot missing at {godot.binary_path()}")
            self.skipTest("Godot not installed; run tools/setup_godot.sh")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "games").mkdir()
            game = newgame.create("kit-game", "Kit Game", "blank", root=tmp)
            project = game / "project"
            ogg = audio.tools_ready()
            if ogg:  # kit test_audio.gd plays it (res://audio/kit_test.ogg)
                audio.convert(test_audio.tone(Path(tmp) / "t.wav"), project / "audio" / "kit_test.ogg")
            self.assertEqual(godot.run(["--import"], project=project, timeout=300)[0], 0)
            tests = sorted((game / kit_sync.ADDON / "tests").glob("test_*.gd"))
            self.assertGreaterEqual(len(tests), 2)
            for test in tests:
                res = "res://addons/tapowl_kit/tests/" + test.name
                code, text = godot.run(["--script", res], project=project, timeout=120)
                self.assertEqual(code, 0, text[-1500:])
                self.assertRegex(text, r"KIT \w+ PASS")
                self.assertEqual([e for e in godot.error_lines(text)], [], text[-1500:])
                if test.name == "test_audio.gd" and ogg:
                    self.assertIn("KIT AUDIO OGG checked", text)


if __name__ == "__main__":
    unittest.main()
