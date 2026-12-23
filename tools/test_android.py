# SPDX-License-Identifier: AGPL-3.0-or-later
"""Android export: preset text, package names, prerequisites, and a real APK where an
SDK exists (TAPOWL_REQUIRE_ANDROID=1 in the android workflow makes a skip a failure)."""
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import export_android
import newgame

REQUIRED = os.environ.get("TAPOWL_REQUIRE_ANDROID") == "1"
DATA = {"id": "tide-pools", "title": 'Say "Hi"', "version": "1.2.3"}


class PresetTest(unittest.TestCase):
    def test_preset_text(self):
        text = export_android.preset_text(DATA)
        self.assertIn('package/unique_name="com.tapowl.tide_pools"', text)
        self.assertIn('package/name="Say \\"Hi\\""', text)
        self.assertIn("version/code=10203", text)
        self.assertIn("architectures/arm64-v8a=true", text)
        self.assertIn("architectures/armeabi-v7a=true", text)
        self.assertIn("architectures/x86_64=false", text)
        self.assertIn("gradle_build/use_gradle_build=false", text)
        emulator = export_android.preset_text(DATA, ["x86_64"])
        self.assertIn("architectures/x86_64=true", emulator)
        self.assertIn("architectures/arm64-v8a=false", emulator)
        self.assertIn('keystore/release=""', text)
        signed = export_android.preset_text(DATA, keystore="/k/debug.keystore")
        self.assertIn('keystore/release="/k/debug.keystore"', signed)
        self.assertIn(f'keystore/release_user="{export_android.KEY_ALIAS}"', signed)

    def test_aab_preset_and_sizes(self):
        text = export_android.preset_text(DATA, aab=True)
        self.assertIn("gradle_build/use_gradle_build=true", text)
        self.assertIn("gradle_build/export_format=1", text)
        self.assertIn("gradle_build/export_format=0", export_android.preset_text(DATA))
        self.assertEqual(export_android.parse_sizes("ABI,MIN,MAX\narm64-v8a,100,120\n"
                                                    "armeabi-v7a,90,99\n"),
                         {"arm64-v8a": 120, "armeabi-v7a": 99})
        with self.assertRaises(export_android.ExportError):
            export_android.parse_sizes("garbage")

    def test_candidate_settings_test_ids_and_emulator(self):
        with tempfile.TemporaryDirectory() as tmp:
            pg = Path(tmp) / "project.godot"
            pg.write_text('config_version=5\n\n[tapowl]\n\nx/y=1\n')
            export_android.project_settings(pg, export_android.candidate_settings(
                "patch-work", ["x86_64"]))
            text = pg.read_text()
            self.assertIn('consent/debug_geography="not_eea"', text)
            self.assertIn('consent/debug_geography_under_age="eea"', text)
            self.assertIn('ads/rewarded_unit="ca-app-pub-3940256099942544/5224354917"', text)
            self.assertIn('[admob]\n\ngeneral/android/app_id="ca-app-pub-3940256099942544~', text)
            self.assertEqual(text.count("[tapowl]"), 1)
            self.assertNotIn("debug_geography", str(export_android.candidate_settings(
                "patch-work", ["arm64-v8a"])))

    def test_store_ids_from_secrets_only(self):
        names = export_android.secret_names("patch-work")
        self.assertEqual(names["app_id"], "ADMOB_APP_ID_PATCH_WORK")
        real = {names["app_id"]: "ca-app-pub-1234567890123456~1234567890",
                names["interstitial"]: "ca-app-pub-1234567890123456/1111111111",
                names["rewarded"]: "ca-app-pub-1234567890123456/2222222222"}
        ids = export_android.ad_ids("patch-work", store=True, env=real)
        self.assertEqual(ids["rewarded"], "ca-app-pub-1234567890123456/2222222222")
        with self.assertRaisesRegex(export_android.ExportError, "needs GitHub Secrets"):
            export_android.ad_ids("patch-work", store=True, env={})
        test_env = dict(real, **{names["rewarded"]: export_android.TEST_ADS["rewarded"]})
        with self.assertRaisesRegex(export_android.ExportError, "store build with AdMob test IDs"):
            export_android.ad_ids("patch-work", store=True, env=test_env)
        with self.assertRaisesRegex(export_android.ExportError, "non-store build with real"):
            export_android.check_ad_ids({"app_id": real[names["app_id"]]}, store=False)
        with self.assertRaisesRegex(export_android.ExportError, "malformed"):
            export_android.check_ad_ids({"rewarded": "ca-app-pub-1234567890123456~1"}, store=True)
        self.assertEqual(export_android.ad_ids("x"), export_android.TEST_ADS)

    def test_plugin_candidates_use_gradle_apk(self):
        self.assertFalse(export_android.uses_plugins(DATA))
        self.assertTrue(export_android.uses_plugins({**DATA, "release": {"android_plugins": True}}))
        text = export_android.preset_text(DATA, gradle=True)
        self.assertIn("gradle_build/use_gradle_build=true", text)
        self.assertIn("gradle_build/export_format=0", text)

    def test_bad_input(self):
        with self.assertRaises(export_android.ExportError):
            export_android.preset_text(DATA, ["mips"])
        with self.assertRaises(export_android.ExportError):
            export_android.package_name("9lives")
        self.assertEqual(export_android.version_code("0.1.0"), 100)

    def test_missing_sdk_is_reported(self):
        env = {k: v for k, v in os.environ.items() if k not in ("ANDROID_HOME", "ANDROID_SDK_ROOT")}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertIn("ANDROID_HOME is not set", export_android.missing())
            with self.assertRaises(export_android.ExportError):
                export_android.export("any")


class ExportTest(unittest.TestCase):
    def test_export_apk(self):
        problems = export_android.missing()
        if problems:
            if REQUIRED:
                raise AssertionError("; ".join(problems))
            self.skipTest("; ".join(problems))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "games").mkdir()
            newgame.create("sort-game", "Sort Game", "sort", root=root)
            before = (root / "games" / "sort-game" / "project" / "export_presets.cfg").read_text()
            report = export_android.export("sort-game", root / "out", root=root)
            self.assertGreater(report["bytes"], 1_000_000)
            with zipfile.ZipFile(report["apk"]) as apk:
                names = apk.namelist()
            libs = {n.split("/")[1] for n in names if n.startswith("lib/")}
            self.assertEqual(libs, {"arm64-v8a", "armeabi-v7a"})
            self.assertIn("AndroidManifest.xml", names)
            after = (root / "games" / "sort-game" / "project" / "export_presets.cfg").read_text()
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
