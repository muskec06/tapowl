# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for the slim export template profile (tools/slim)."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "slim"))
import scons_args  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import godot  # noqa: E402

PIN = Path(__file__).resolve().parent / "godot-version.json"


class SlimProfileTest(unittest.TestCase):
    def test_every_entry_has_a_reason(self):
        profile = scons_args.load()
        entries = list(profile["common"].values())
        for flags in profile["platforms"].values():
            entries += list(flags.values())
        for value, reason in entries:
            self.assertTrue(value and reason.strip())
        for name, reason in profile["modules"].items():
            self.assertTrue(reason.strip(), name)

    def test_args(self):
        web = scons_args.args("web")
        self.assertIn("platform=web", web)
        self.assertIn("threads=no", web)
        self.assertIn("target=template_release", web)
        self.assertIn("disable_3d=yes", web)
        self.assertIn("modules_enabled_by_default=no", web)
        self.assertIn("module_gdscript_enabled=yes", web)
        self.assertNotIn("swappy=no", web)
        android = scons_args.args("android", "arm64")
        self.assertIn("arch=arm64", android)
        self.assertIn("swappy=no", android)
        with self.assertRaises(ValueError):
            scons_args.args("ios")

    def test_hash_is_short_and_stable(self):
        h = scons_args.profile_hash()
        self.assertRegex(h, r"^[0-9a-f]{10}$")
        self.assertEqual(h, scons_args.profile_hash())

    def test_pin_matches_profile(self):
        pin = json.loads(PIN.read_text()).get("slim_templates")
        if pin is None:
            self.skipTest("slim templates not pinned yet")
        self.assertEqual(pin["tag"], "slim-" + scons_args.profile_hash())
        self.assertTrue(pin["base_url"].endswith("/" + pin["tag"]))
        self.assertEqual(sorted(pin["files"]),
                         ["android_release.apk", "android_source.zip", "web_nothreads_release.zip"])
        for value in pin["files"].values():
            self.assertRegex(value, r"^[0-9a-f]{128}$")


class TemplateEnvTest(unittest.TestCase):
    def test_stock_fallback_and_slim_links(self):
        if godot.slim_dir() is None:
            self.skipTest("slim templates not pinned yet")
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.dict(os.environ, {"TAPOWL_CACHE": tmp, "TAPOWL_REQUIRE_SLIM": ""}):
            self.assertEqual(godot.template_env(), ({}, "stock"))
            self.assertEqual(godot.template_env(stock=True), ({}, "stock"))
            with mock.patch.dict(os.environ, {"TAPOWL_REQUIRE_SLIM": "1"}):
                with self.assertRaises(FileNotFoundError):
                    godot.template_env()
            folder = godot.slim_dir()
            folder.mkdir(parents=True)
            for name in godot.pinned()["slim_templates"]["files"]:
                (folder / name).write_text(name)
            env, kind = godot.template_env()
            self.assertEqual(kind, "slim")
            version = godot.pinned()["version"].replace("-", ".")
            target = Path(env["XDG_DATA_HOME"]) / "godot" / "export_templates" / version
            self.assertEqual((target / "android_release.apk").read_text(), "android_release.apk")
            self.assertEqual(godot.template_env()[1], "slim")  # idempotent


if __name__ == "__main__":
    unittest.main()
