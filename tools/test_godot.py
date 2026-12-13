# SPDX-License-Identifier: AGPL-3.0-or-later
import json
import os
import unittest
from pathlib import Path

import godot

SMOKE = Path(__file__).resolve().parent / "fixtures" / "smoke"
REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"


class PinTest(unittest.TestCase):
    def test_pin_file_is_complete(self):
        pin = json.loads(godot.PIN.read_text())
        self.assertRegex(pin["version"], r"^4\.\d+(\.\d+)?-stable$")
        for key in ("editor", "export_templates"):
            self.assertIn(pin["version"], pin[key]["archive"])
            self.assertRegex(pin[key]["sha512"], r"^[0-9a-f]{128}$")

    def test_binary_path_honours_env(self):
        old = os.environ.get("GODOT_BIN")
        os.environ["GODOT_BIN"] = "/x/godot"
        try:
            self.assertEqual(godot.binary_path(), Path("/x/godot"))
        finally:
            if old is None:
                del os.environ["GODOT_BIN"]
            else:
                os.environ["GODOT_BIN"] = old

    def test_error_lines(self):
        text = "ok\nSCRIPT ERROR: bad\nfine\nERROR: worse\n"
        self.assertEqual(godot.error_lines(text), ["SCRIPT ERROR: bad", "ERROR: worse"])


class SmokeTest(unittest.TestCase):
    def setUp(self):
        if not godot.binary_path().exists():
            if REQUIRED:
                self.fail(f"Godot missing at {godot.binary_path()}")
            self.skipTest("Godot not installed; run tools/setup_godot.sh")

    def test_smoke_project_runs_headless(self):
        code, text = godot.run(["--script", "res://smoke.gd"], project=SMOKE, timeout=60)
        self.assertEqual(code, 0, text[-2000:])
        self.assertIn("tapowl-smoke: ok 4.", text)
        self.assertEqual(godot.error_lines(text), [], text[-2000:])


if __name__ == "__main__":
    unittest.main()
