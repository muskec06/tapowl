# SPDX-License-Identifier: AGPL-3.0-or-later
"""android_smoke helpers: screen parsing, dp to px, logcat checks (no emulator needed)."""
import unittest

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
        err = GOOD + "E/godot   ( 4242): SCRIPT ERROR: Invalid call\n"
        self.assertTrue(smoke.problems(err, PKG)[0].startswith("godot:"))
        self.assertIn("did not start", smoke.problems("", PKG, expect_win=False)[0])


if __name__ == "__main__":
    unittest.main()
