# SPDX-License-Identifier: AGPL-3.0-or-later
"""android_smoke helpers: screen parsing, dp to px, logcat checks (no emulator needed)."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import android_smoke as smoke

PKG = "com.tapowl.tide_pools"
GOOD = ("I/godot   ( 4242): Godot Engine v4.8.stable.official - https://godotengine.org\n"
        "I/godot   ( 4242): TAPOWL won level 1\n")


class SmokeTest(unittest.TestCase):
    def test_screen(self):
        self.assertEqual(smoke.screen("Physical size: 1080x2400\n", "Physical density: 420\n"),
                         (1080, 2400, 420))
        self.assertEqual(smoke.screen("Physical size: 1080x2400\nOverride size: 720x1600\n",
                                      "Physical density: 420\nOverride density: 320\n"),
                         (720, 1600, 320))
        with self.assertRaises(smoke.SmokeError):
            smoke.screen("", "")

    def test_dp_and_px(self):
        self.assertEqual(smoke.phone_dp(1080, 2400, 420), (411, 914))
        plan = {"moves": 1, "steps": [{"tap": [100, 200], "wait": 5}, {"shot": "menu"}]}
        px = smoke.to_px(plan, 320)
        self.assertEqual(px["steps"][0]["tap"], [200, 400])
        self.assertEqual(plan["steps"][0]["tap"], [100, 200])  # input unchanged

    def test_problems(self):
        self.assertEqual(smoke.problems(GOOD, PKG), [])
        self.assertEqual(smoke.problems(GOOD.splitlines()[0], PKG, expect_win=False), [])
        self.assertIn("level 1 was not won", smoke.problems(GOOD.splitlines()[0], PKG)[0])
        crash = GOOD + "E/AndroidRuntime( 4242): FATAL EXCEPTION: main\n"
        self.assertTrue(smoke.problems(crash, PKG)[0].startswith("crash:"))
        anr = GOOD + f"E/ActivityManager(  500): ANR in {PKG}\n"
        self.assertEqual(smoke.problems(anr, PKG), [f"ANR in {PKG}"])
        err = GOOD + ("E/godot   ( 4242): SCRIPT ERROR: Invalid call\n"
                      "E/godot   ( 4242):    at: _on_tap (res://scenes/level.gd:12)\n")
        self.assertEqual(smoke.problems(err, PKG), ["godot: SCRIPT ERROR: Invalid call"])
        gpu = GOOD + ("E/godot   ( 4242): ERROR: SceneShaderGLES3: Program linking failed:\n"
                      "E/godot   ( 4242): Fragment shader active uniforms exceed limit\n"
                      "E/godot   ( 4242):    at: _display_error_with_code (drivers/gles3/shader_gles3.cpp:275)\n"
                      "E/godot   ( 4242): ERROR: Method/function failed.\n"
                      "E/godot   ( 4242):    at: _compile_specialization (drivers/gles3/shader_gles3.cpp:477)\n")
        self.assertEqual(smoke.problems(gpu, PKG), [])
        self.assertIn("did not start", smoke.problems("", PKG, expect_win=False)[0])


    def test_consent_line(self):
        log = ("I/godot   ( 1): tapowl-consent: unknown via ump (error: timed out)\n"
               "I/godot   ( 1): tapowl-consent: not_required via ump\n")
        self.assertEqual(smoke.consent_line(log), "not_required via ump")
        self.assertEqual(smoke.consent_line("nothing"), "")

    def test_age_buttons(self):
        log = "I/godot   ( 1): TAPOWL age under_18=540,1200 adult=540,1360\n"
        self.assertEqual(smoke.age_buttons(log), {"under_18": (540, 1200), "adult": (540, 1360)})
        self.assertEqual(smoke.age_buttons("nothing"), {})

    def test_back_problems(self):
        log = "I/godot ( 1): TAPOWL back menu\nI/godot ( 1): TAPOWL back quit\n"
        self.assertEqual(smoke.back_problems(log, True), [])
        self.assertEqual(len(smoke.back_problems(log, False)), 1)
        self.assertEqual(len(smoke.back_problems("", False)), 2)

    def test_result_file(self):
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(smoke, "run", return_value={"problems": [], "screen": [1, 2, 3]}):
            self.assertEqual(smoke.main(["g", "--apk", "g.apk", "--out", tmp]), 0)
            self.assertEqual((Path(tmp) / "result.txt").read_text(),
                             "PASS android g [1, 2, 3] started, level 1 won\n")


if __name__ == "__main__":
    unittest.main()
