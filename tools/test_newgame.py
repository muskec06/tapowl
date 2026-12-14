# SPDX-License-Identifier: AGPL-3.0-or-later
import json
import os
import tempfile
import unittest
from pathlib import Path

import godot
import kit_sync
import manifest
import newgame

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"


class ScaffoldTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        (cls.root / "games").mkdir()
        cls.game = newgame.create("test-game", 'My "Test" Game', "blank", root=cls.root,
                                  today="2026-12-13")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_layout_and_manifest(self):
        data = manifest.load(self.game / "game.json")
        self.assertEqual((data["template"], data["stage"], data["created"]),
                         ("blank", "brief", "2026-12-13"))
        self.assertEqual(data["kit_version"], kit_sync.kit_version())
        for rel in ("STATUS.md", "assets.json", "design", "store", "tests/test_rules.gd",
                    "project/project.godot", "project/export_presets.cfg",
                    "project/rules/rules.gd", "project/scenes/level.tscn",
                    "project/i18n/en.po", "project/i18n/tr.po",
                    "project/addons/tapowl_kit/VERSION"):
            self.assertTrue((self.game / rel).exists(), rel)
        assets = json.loads((self.game / "assets.json").read_text())["assets"]
        self.assertEqual([a["path"] for a in assets],
                         ["project/icon.svg", "synth:tap", "synth:pop", "synth:success", "synth:fail"])
        self.assertTrue(all(a["source"] and a["license"] for a in assets))

    def test_placeholders_filled(self):
        for path in self.game.rglob("*"):
            if path.is_file() and path.suffix in newgame.TEXT_SUFFIXES:
                self.assertNotIn("{{", path.read_text(), path)
        project = (self.game / "project" / "project.godot").read_text()
        self.assertIn("config/name=\"My 'Test' Game\"", project)
        self.assertIn('Flow="*res://addons/tapowl_kit/flow/flow.gd"', project)
        self.assertIn('run/main_scene="res://addons/tapowl_kit/flow/boot.tscn"', project)
        self.assertIn('package/unique_name="com.tapowl.test_game"',
                      (self.game / "project" / "export_presets.cfg").read_text())

    def test_registry_updated(self):
        self.assertIn("| test-game | blank | brief | - | 2026-12-13 |",
                      (self.root / "games" / "REGISTRY.md").read_text())

    def test_refusals(self):
        for gid, template in (("Bad_Id", "blank"), ("test-game", "blank"), ("other", "merge"),
                              ("other", "nope")):
            with self.assertRaises(newgame.ScaffoldError, msg=(gid, template)):
                newgame.create(gid, "X", template, root=self.root)
        self.assertFalse((self.root / "games" / "other").exists())

    def test_kit_sync_reports_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp) / "kit"
            kit.mkdir()
            (kit / "VERSION").write_text("9.9.9\n")
            (kit / "a.gd").write_text("a")
            game = Path(tmp) / "g"
            (game / "project").mkdir(parents=True)
            (game / "game.json").write_text('{"kit_version": "0.1.0"}')
            self.assertEqual(kit_sync.sync(game, kit),
                             ["added VERSION", "added a.gd", "kit_version 9.9.9"])
            self.assertEqual(kit_sync.sync(game, kit), [])
            (kit / "a.gd").write_text("b")
            (kit / "b.gd").write_text("c")
            self.assertEqual(kit_sync.sync(game, kit), ["added b.gd", "changed a.gd"])
            (kit / "b.gd").unlink()
            self.assertEqual(kit_sync.sync(game, kit), ["removed b.gd"])

    def test_headless(self):
        if not godot.binary_path().exists():
            if REQUIRED:
                self.fail(f"Godot missing at {godot.binary_path()}")
            self.skipTest("Godot not installed; run tools/setup_godot.sh")
        project = self.game / "project"
        code, text = godot.run(["--import"], project=project, timeout=120)
        self.assertEqual(code, 0, text[-2000:])
        code, text = godot.run(["--script", str(self.game / "tests" / "test_rules.gd")],
                               project=project, timeout=60)
        self.assertEqual(code, 0, text[-2000:])
        self.assertIn("RULES PASS", text)
        code, text = godot.run(["--fixed-fps", "60", "--quit-after", "120"], project=project,
                               timeout=60)
        self.assertIn("FLOW menu", text)
        self.assertEqual(code, 0, text[-2000:])
        self.assertEqual(godot.error_lines(text), [], text[-2000:])


if __name__ == "__main__":
    unittest.main()
