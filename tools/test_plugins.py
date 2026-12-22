# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/plugins.py (offline; fetch uses file:// URLs)."""

import copy
import hashlib
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot  # noqa: E402
import plugins  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class PinsTest(unittest.TestCase):
    def test_repo_pins_are_fine(self):
        self.assertEqual(plugins.problems(plugins.load()), [])

    def test_bad_license_and_sha_are_reported(self):
        pins = copy.deepcopy(plugins.load())
        p = pins["plugins"]["billing"]
        p["license"] = "GPL-2.0-only"
        next(iter(p["files"].values()))["sha512"] = "abc"
        bad = plugins.problems(pins)
        self.assertTrue(any("license" in b for b in bad))
        self.assertTrue(any("sha512" in b for b in bad))

    def test_url_must_be_a_release_download_and_target_under_addons(self):
        pins = copy.deepcopy(plugins.load())
        f = next(iter(pins["plugins"]["admob"]["files"].values()))
        f["url"] = "https://example.com/x.zip"
        f["install"]["to"] = "../outside/"
        bad = plugins.problems(pins)
        self.assertTrue(any("url" in b for b in bad))
        self.assertTrue(any("addons/" in b for b in bad))


class PlanTest(unittest.TestCase):
    def test_from_skip_and_only(self):
        entries = ["p/addons/a/x.gd", "p/addons/a/skills/S.md", "p/addons/a/", "other/y"]
        rule = {"from": "p/addons/a/", "to": "addons/a/", "skip": ["skills/"]}
        self.assertEqual(plugins.plan_entries(entries, rule), {"p/addons/a/x.gd": "addons/a/x.gd"})
        rule = {"from": "", "to": "addons/b/", "only": ["package.gd", "ads/"]}
        got = plugins.plan_entries(["package.gd", "ads/l.aar", "applovin/l.aar"], rule)
        self.assertEqual(sorted(got.values()), ["addons/b/ads/l.aar", "addons/b/package.gd"])

    def test_escaping_entry_fails(self):
        with self.assertRaises(plugins.PluginError):
            plugins.plan_entries(["x/../../evil.gd"], {"from": "x/", "to": "addons/x/"})


class InstallTest(unittest.TestCase):
    def test_enable_editor_plugins_adds_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            pg = Path(tmp) / "project.godot"
            pg.write_text('config_version=5\n\n[editor_plugins]\n\nenabled=PackedStringArray("res://addons/x/plugin.cfg")\n\n[other]\na=1\n')
            plugins.enable_editor_plugins(pg, ["res://addons/admob/plugin.cfg"])
            plugins.enable_editor_plugins(pg, ["res://addons/admob/plugin.cfg"])
            text = pg.read_text()
            self.assertIn('enabled=PackedStringArray("res://addons/x/plugin.cfg", '
                          '"res://addons/admob/plugin.cfg")', text)
            self.assertEqual(text.count("[editor_plugins]"), 1)
            self.assertIn("[other]\na=1", text)
            pg.write_text("config_version=5\n")
            plugins.enable_editor_plugins(pg, ["res://addons/b/plugin.cfg"])
            self.assertTrue(pg.read_text().endswith(
                '[editor_plugins]\n\nenabled=PackedStringArray("res://addons/b/plugin.cfg")\n'))

    def test_install_unpacks_markers_and_plugins(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "a.zip"
            with zipfile.ZipFile(src, "w") as z:
                z.writestr("top/addons/admob/plugin.cfg", "[plugin]\n")
                z.writestr("top/addons/admob/skills/S.md", "x")
            pins = {"plugins": {"admob": {"version": "v1", "files": {"a.zip": {
                "url": src.as_uri(), "sha512": plugins.sha512(src),
                "install": {"from": "top/addons/admob/", "to": "addons/admob/",
                            "skip": ["skills/"]}}}}}}
            project = root / "project"
            project.mkdir()
            (project / "project.godot").write_text("config_version=5\n")
            with mock.patch.dict(os.environ, {"TAPOWL_CACHE": str(root / "cache")}):
                plugins.install(project, pins=pins, log=lambda _: None)
            self.assertTrue((project / "addons/admob/plugin.cfg").exists())
            self.assertFalse((project / "addons/admob/skills").exists())
            self.assertIn('"v1"', (project / "addons/admob/ios/bin/package.gd").read_text())
            self.assertTrue((project / "addons/admob/csharp/.gdignore").exists())
            self.assertIn("res://addons/admob/plugin.cfg", (project / "project.godot").read_text())


class NoticesTest(unittest.TestCase):
    def test_every_plugin_and_the_font_have_a_notice(self):
        kit = Path(__file__).resolve().parent.parent / "kit"
        notices = json.loads((kit / "legal" / "notices.json").read_text())["notices"]
        by_plugin = {n["plugin"]: n for n in notices if "plugin" in n}
        pins = json.loads((Path(__file__).resolve().parent / "plugins.json").read_text())["plugins"]
        self.assertEqual(set(by_plugin), set(pins))
        for key, pin in pins.items():
            self.assertEqual(by_plugin[key]["license"], pin["license"])
            self.assertIn("Copyright", by_plugin[key]["text"])
            self.assertIn("Permission is hereby granted", by_plugin[key]["text"])
        font = (kit / "ui" / "fonts" / "OFL.txt").read_text().strip()
        self.assertIn(font, [n["text"] for n in notices])



class CandidateExportTest(unittest.TestCase):
    """The installed plugins compile next to the kit (an Android .pck export runs every
    export plugin and script without the Android SDK). Needs Godot and the network."""

    def setUp(self):
        if not godot.binary_path().exists():
            if os.environ.get("TAPOWL_REQUIRE_GODOT") == "1":
                self.fail(f"Godot missing at {godot.binary_path()}")
            self.skipTest("Godot not installed; run tools/setup_godot.sh")

    def test_patchwork_pck_has_no_script_errors(self):
        import export_android
        import manifest
        import shutil
        data = manifest.load(ROOT / "games" / "patchwork" / "game.json")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            shutil.copytree(ROOT / "games" / "patchwork" / "project", project,
                            ignore=shutil.ignore_patterns("build", "export_presets.cfg"))
            (project / "export_presets.cfg").write_text(
                export_android.preset_text(data, gradle=True))
            plugins.install(project, log=lambda _: None)
            code, text = godot.run(["--import"], project, timeout=600)
            self.assertEqual(code, 0, text[-2000:])
            code, text = godot.run(["--export-pack", "Android", str(Path(tmp) / "x.pck")],
                                   project, timeout=600)
            self.assertEqual(code, 0, text[-2000:])
            errors = [e for e in godot.error_lines(text)
                      if not any(k in e for k in export_android.BENIGN)]
            self.assertEqual(errors, [], text[-2000:])


class FetchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.src = root / "src.zip"
        self.src.write_bytes(b"plugin bytes")
        self.pins = {"plugins": {"demo": {"version": "1.0", "files": {"src.zip": {
            "url": self.src.as_uri(), "sha512": hashlib.sha512(b"plugin bytes").hexdigest()}}}}}
        self.env = mock.patch.dict(os.environ, {"TAPOWL_CACHE": str(root / "cache")})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_downloads_once_and_verifies(self):
        logs = []
        paths = plugins.fetch(pins=self.pins, log=logs.append)
        self.assertEqual(paths[0].read_bytes(), b"plugin bytes")
        plugins.fetch(pins=self.pins, log=logs.append)
        self.assertEqual(sum("downloaded" in line for line in logs), 1)

    def test_mismatch_fails_and_removes_file(self):
        self.pins["plugins"]["demo"]["files"]["src.zip"]["sha512"] = "0" * 128
        with self.assertRaises(plugins.PluginError):
            plugins.fetch(pins=self.pins, log=lambda _: None)
        self.assertFalse(plugins.file_path("demo", "src.zip", self.pins).exists())

    def test_unknown_plugin(self):
        with self.assertRaises(plugins.PluginError):
            plugins.fetch(["nope"], pins=self.pins, log=lambda _: None)


if __name__ == "__main__":
    unittest.main()
