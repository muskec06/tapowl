# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tests for tools/plugins.py (offline; fetch uses file:// URLs)."""

import copy
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plugins  # noqa: E402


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
