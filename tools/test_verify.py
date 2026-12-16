# SPDX-License-Identifier: AGPL-3.0-or-later
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

import godot
import manifest
import newgame
import verify

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
HAS_GODOT = godot.binary_path().exists()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name) / "base"
        (cls.base / "games").mkdir(parents=True)
        newgame.create("gate-game", "Gate Game", "blank", root=cls.base)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.root = Path(self.tmp.name) / self.id().rsplit(".", 1)[-1]
        shutil.copytree(self.base, self.root)
        self.game = self.root / "games" / "gate-game"

    def run_gates(self, *gates):
        out = io.StringIO()
        results = verify.verify("gate-game", list(gates), root=self.root, out=out)
        return results, out.getvalue()

    def edit(self, rel, old, new):
        path = self.game / rel
        text = path.read_text()
        self.assertIn(old, text)
        path.write_text(text.replace(old, new))

    def set_playtest(self, **values):
        path = self.game / "game.json"
        data = json.loads(path.read_text())
        data["playtest"].update(values)
        path.write_text(json.dumps(data))


class PlainGatesTest(Base):
    def test_stage_map(self):
        self.assertEqual(set(verify.STAGE_GATES), set(manifest.STAGES))
        self.assertEqual(verify.passed_gates("brief"), ["size"])
        self.assertEqual(verify.passed_gates("polish"), verify.STAGE_GATES["content"])
        self.assertEqual(verify.passed_gates("demo"), verify.STAGE_GATES["verified"])
        for gates in verify.STAGE_GATES.values():
            self.assertTrue(set(gates) <= set(verify.GATES))
            self.assertIn("size", gates)
        self.assertEqual(verify.STAGE_GATES["content"],
                         verify.STAGE_GATES["greybox"] + ["difficulty", "i18n", "monetization", "assets"])
        self.assertEqual(verify.STAGE_GATES["polish"], verify.STAGE_GATES["content"]
                         + ["input", "onboarding", "readability", "feel"])

    def test_contrast(self):
        self.assertAlmostEqual(verify.contrast("ffffff", "000000"), 21.0, places=1)
        self.assertAlmostEqual(verify.contrast("777777", "777777"), 1.0)

    def test_ui_problem_checks(self):
        def control(path, rect, **kw):
            return {"path": path, "rect": rect, "interactive": kw.pop("interactive", True),
                    "disabled": False, **kw}
        dump = {"screen": "s", "locale": "en", "size": [390, 844], "safe": [0, 40, 390, 760],
                "controls": [control("A", [10, 100, 60, 60]), control("B", [60, 110, 60, 60]),
                             control("A/C", [10, 100, 48, 48]), control("D", [10, 300, 30, 60]),
                             control("L", [10, 10, 100, 20], interactive=False, text="hi",
                                     font_px=12, fg="777777", bg="747474")]}
        problems = verify.input_problems([dump], {"s": [], "t": ["s"]})
        self.assertEqual(len(problems), 3, problems)
        self.assertTrue(any("A overlaps B" in p for p in problems))
        self.assertTrue(any("D 30x60" in p for p in problems))
        self.assertTrue(any("s is a dead end" in p for p in problems))
        problems = verify.readability_problems([dump])
        self.assertEqual(len(problems), 3, problems)
        self.assertTrue(any("outside the safe area" in p for p in problems))
        self.assertTrue(any("12 px < 14" in p for p in problems))
        self.assertTrue(any("contrast 1.0" in p and "< 4.5" in p for p in problems))

    def test_size_passes_and_records(self):
        results, out = self.run_gates("size")
        self.assertEqual(results, {"size": "pass"})
        self.assertRegex(out, r"^PASS size gate-game ")
        verify.verify("gate-game", ["size"], root=self.root, record=True, out=io.StringIO())
        self.assertEqual(manifest.load(self.game / "game.json")["gates"], {"size": "pass"})
        self.assertTrue((self.root / "build" / "logs" / "verify-gate-game.log").exists())

    def test_placeholders(self):
        self.assertEqual(verify.placeholders("%d of {total}, 100%% done, %.1f"),
                         ["%.1f", "%d", "{total}"])

    def test_i18n_fails_on_placeholder_mismatch(self):
        self.edit("project/i18n/tr.po", '"Seviye %d"', '"Seviye"')
        results, out = self.run_gates("i18n")
        self.assertEqual(results["i18n"], "fail")
        self.assertIn("LEVEL_N: placeholders en ['%d'] != tr []", out)

    def test_i18n_fails_on_missing_key(self):
        self.edit("project/i18n/tr.po", 'msgid "WON"\nmsgstr "Çözüldü!"', "")
        results, out = self.run_gates("i18n")
        self.assertEqual(results["i18n"], "fail")
        self.assertIn("FAIL i18n gate-game tr: 1 missing (WON)", out)

    def test_i18n_fails_on_key_used_in_code(self):
        self.edit("project/scenes/menu.gd", 'tr("TITLE")', 'tr("HEADLINE")')
        self.assertIn("en: 1 missing (HEADLINE)", self.run_gates("i18n")[1])

    def test_size_fails_over_budget(self):
        (self.game / "store" / "big.bin").write_bytes(b"\0" * (verify.SIZE_LIMIT + 1))
        (self.game / "project" / ".godot").mkdir(exist_ok=True)
        results, out = self.run_gates("size")
        self.assertEqual(results["size"], "fail")
        self.assertIn("> 5 MB", out)

    def test_size_budget_enforced_from_verified(self):
        data = json.loads((self.game / "game.json").read_text())
        data["size"] = {"measured": "2026-12-15", "web_download": 9 * 1024 * 1024}
        (self.game / "game.json").write_text(json.dumps(data))
        results, out = self.run_gates("size")
        if manifest.STAGES.index(data["stage"]) < manifest.STAGES.index("verified"):
            self.assertEqual(results["size"], "pass")
            self.assertIn("warning: web download 9.0 MB > 8 MB", out)
        data["stage"] = "verified"
        (self.game / "game.json").write_text(json.dumps(data))
        results, out = self.run_gates("size")
        self.assertEqual(results["size"], "fail")
        self.assertIn("over budget: web download 9.0 MB > 8 MB", out)

    def test_monetization_fails_on_direct_provider_call(self):
        self.edit("project/scenes/level.gd", "\tstate = rules.new_game(level, level)\n",
                  "\tstate = rules.new_game(level, level)\n\tAds.provider.show(\"rewarded\", \"hint\", get_tree())\n")
        results, out = self.run_gates("monetization")
        self.assertEqual(results["monetization"], "fail")
        self.assertIn("scenes/level.gd:", out)
        self.assertIn("use offer_rewarded/on_level_end", out)

    def test_monetization_fails_when_config_out_of_sync(self):
        self.edit("project/monetization.json", '"first_level": 5', '"first_level": 2')
        results, out = self.run_gates("monetization")
        self.assertEqual(results["monetization"], "fail")
        self.assertIn("differs from game.json", out)

    def test_check_ad_history(self):
        money = {"rewarded": ["hint"], "interstitial": {"first_level": 5, "every_levels": 3}}
        def replay(*shown, rewards=("hint",)):
            history = [{"kind": "interstitial", "level": lv, "t": t, "payer": False}
                       for lv, t in shown]
            return {"history": history, "bought": "remove_ads", "buy_at": 20,
                    "quiet_seconds": 180, "rewards": list(rewards), "unconfigured_refused": True}
        self.assertEqual(verify.check_ad_history(replay((5, 200), (8, 320)), money), "")
        self.assertIn("level 3 < 5", verify.check_ad_history(replay((3, 200)), money))
        self.assertIn("first minutes", verify.check_ad_history(replay((5, 100)), money))
        self.assertIn("< every 3", verify.check_ad_history(replay((5, 200), (6, 240)), money))
        self.assertIn("payer", verify.check_ad_history(replay((5, 200), (21, 900)), money))
        self.assertIn("never allow", verify.check_ad_history(replay(), money))
        self.assertIn("rewards", verify.check_ad_history(replay((5, 200), rewards=()), money))

    def test_unknown_gate(self):
        with self.assertRaises(ValueError):
            self.run_gates("nope")


@unittest.skipUnless(HAS_GODOT or REQUIRED, "Godot not installed; run tools/setup_godot.sh")
class GodotGatesTest(Base):
    def test_all_pass_on_blank(self):
        # Brief, feel and store need reviews or store files (test_review, test_feel, test_store).
        skip = ("brief", "feel", "store")
        results, out = self.run_gates(*[g for g in verify.GATES if g not in skip])
        self.assertEqual(set(results.values()), {"pass"}, out)

    def test_i18n_passes_with_layout(self):
        results, out = self.run_gates("i18n")
        self.assertEqual(results["i18n"], "pass", out)
        self.assertRegex(out, r"keys in en, tr; \d+ texts fit 390x844")

    def test_i18n_fails_on_overflow(self):
        self.edit("project/i18n/tr.po", 'msgstr "Oyna"',
                  'msgstr "Oynamayabileceklerimizdenmişsinizcesinedenböylece"')
        results, out = self.run_gates("i18n")
        self.assertEqual(results["i18n"], "fail", out)
        self.assertIn("overflow: tr menu", out)

    def test_ui_gates_pass_on_blank(self):
        results, out = self.run_gates("input", "onboarding", "readability")
        self.assertEqual(set(results.values()), {"pass"}, out)
        self.assertIn("hint-only bot won level 1", out)

    def test_input_fails_on_small_target(self):
        self.edit("project/scenes/menu.gd", "\tvar box := UI.screen_root(self)\n",
                  "\tvar box := UI.screen_root(self)\n\tvar tiny := TextureButton.new()\n"
                  "\ttiny.custom_minimum_size = Vector2(20, 20)\n"
                  "\ttiny.size_flags_horizontal = Control.SIZE_SHRINK_CENTER\n"
                  "\tbox.add_child(tiny)\n")
        results, out = self.run_gates("input")
        self.assertEqual(results["input"], "fail", out)
        self.assertRegex(out, r"en menu \S*TextureButton\S* \d+x\d+ < 48")

    def test_input_fails_on_dead_end(self):
        self.edit("project/scenes/result.gd", 'func(): Flow.goto("level", {"level": level})',
                  "func(): pass")
        self.edit("project/scenes/result.gd", 'func(): Flow.goto("menu")', "func(): pass")
        results, out = self.run_gates("input")
        self.assertEqual(results["input"], "fail", out)
        self.assertIn("result is a dead end", out)

    def test_onboarding_fails_without_hint(self):
        self.edit("project/scenes/level.gd", "\treturn action_buttons.get(rules.hint(state))",
                  "\treturn null")
        results, out = self.run_gates("onboarding")
        self.assertEqual(results["onboarding"], "fail", out)
        self.assertIn("no hint shown", out)

    def test_readability_fails_on_low_contrast(self):
        self.edit("project/ui/palette.json", '"text_muted": "#b5c0d4"', '"text_muted": "#3a4766"')
        results, out = self.run_gates("readability")
        self.assertEqual(results["readability"], "fail", out)
        self.assertRegex(out, r"contrast \d\.\d\d < 4\.5")

    def test_monetization_fails_on_early_interstitial(self):
        self.edit("project/addons/tapowl_kit/money/ads.gd",
                  "func interstitial_block(level: int) -> String:\n",
                  "func interstitial_block(level: int) -> String:\n\treturn \"\"\n")
        results, out = self.run_gates("monetization")
        self.assertEqual(results["monetization"], "fail", out)
        self.assertIn("interstitial at level 1 < 5", out)

    def test_launch_fails_on_runtime_error(self):
        self.edit("project/scenes/menu.gd", "\tvar box := UI.screen_root(self)\n",
                  "\tvar box := UI.screen_root(self)\n\tbox.no_such_call()\n")
        results, out = self.run_gates("launch")
        self.assertEqual(results["launch"], "fail", out)
        self.assertIn("no_such_call", out)

    def test_rules_fails_on_failing_test(self):
        self.edit("tests/test_rules.gd", "func _init() -> void:\n",
                  "func _init() -> void:\n\tcheck(false, \"forced\")\n")
        results, out = self.run_gates("rules")
        self.assertEqual(results["rules"], "fail", out)
        self.assertIn("test_rules.gd", out)

    def test_rules_fails_when_not_deterministic(self):
        (self.game / "tests" / "test_rules.gd").unlink()
        (self.game / "tests" / "test_ok.gd").write_text("extends SceneTree\n\n\nfunc _init() -> void:\n\tquit(0)\n")
        self.edit("project/rules/rules.gd", "rng.seed = hash([seed_value, level])", "rng.randomize()")
        results, out = self.run_gates("rules")
        self.assertEqual(results["rules"], "fail", out)
        self.assertIn("same seed gave different results", out)

    def test_solvable_fails_on_bad_hint(self):
        self.edit("project/rules/rules.gd", "mini(left, ACTIONS.back())", "ACTIONS.back()")
        results, out = self.run_gates("solvable")
        self.assertEqual(results["solvable"], "fail", out)
        self.assertIn("greedy lost", out)

    def test_difficulty_fails_on_threshold(self):
        self.set_playtest(difficulty={"random_max_win": 0.05, "greedy_min_win": 0.9})
        results, out = self.run_gates("difficulty")
        self.assertEqual(results["difficulty"], "fail", out)
        self.assertIn("random wins", out)


if __name__ == "__main__":
    unittest.main()
