# SPDX-License-Identifier: AGPL-3.0-or-later
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

import manifest

VALID = Path(__file__).resolve().parent / "fixtures" / "manifests" / "valid-game" / "game.json"


def valid():
    return json.loads(VALID.read_text())


class ManifestTest(unittest.TestCase):
    def errors(self, data, folder_id="valid-game"):
        return manifest.validate(data, "g.json", folder_id)

    def test_fixture_is_valid(self):
        self.assertEqual(manifest.load(VALID)["id"], "valid-game")

    def test_missing_and_wrong_types_are_positioned(self):
        data = valid()
        del data["title"]
        data["viewport"]["width"] = "720"
        data["playtest"]["episodes"] = True
        self.assertEqual(self.errors(data), [
            "g.json:title missing",
            "g.json:viewport.width must be int",
            "g.json:playtest.episodes must be int",
        ])

    def test_enums_and_patterns(self):
        cases = {
            ("stage", "beta"): "g.json:stage must be one of",
            ("state", "done"): "g.json:state must be one of",
            ("template", "shooter"): "g.json:template must be one of",
            ("version", "1.0"): "g.json:version must be semver",
            ("created", "2026/12/01"): "g.json:created must be YYYY-MM-DD",
        }
        for (field, value), message in cases.items():
            data = valid()
            data[field] = value
            errs = self.errors(data)
            self.assertTrue(errs and errs[0].startswith(message), (field, errs))

    def test_id_must_match_folder(self):
        self.assertEqual(self.errors(valid(), "other"),
                         ["g.json:id must equal folder name 'other'"])
        data = valid()
        data["id"] = "Bad_Id"
        self.assertIn("g.json:id must be a lowercase slug, got 'Bad_Id'", self.errors(data, None))

    def test_locales_need_en_and_tr(self):
        data = valid()
        data["locales"] = ["en", "en"]
        self.assertEqual(self.errors(data),
                         ["g.json:locales has duplicates", "g.json:locales must include 'tr'"])

    def test_monetization_rules(self):
        data = valid()
        money = data["monetization"]
        money["rewarded"].append("free_coins")
        money["interstitial"]["first_level"] = 2
        money["products"].append(copy.deepcopy(money["products"][0]))
        money["products"][1]["price_usd"] = 0
        self.assertEqual(self.errors(data), [
            "g.json:monetization.rewarded[3] must be one of "
            + ", ".join(manifest.REWARDED) + ", got 'free_coins'",
            "g.json:monetization.interstitial.first_level must be >= 5",
            "g.json:monetization.products[1].price_usd must be between 0 and 100",
            "g.json:monetization.products[2].id duplicate 'remove_ads'",
        ])

    def test_gates_and_unknown_fields(self):
        data = valid()
        data["gates"] = {"launch": "ok", "speed": "pass"}
        data["extra"] = 1
        self.assertEqual(self.errors(data), [
            "g.json:gates.launch must be one of pass, fail, got 'ok'",
            "g.json:gates.speed unknown gate",
            "g.json:extra unknown field",
        ])
        del data["gates"], data["extra"]
        self.assertEqual(self.errors(data), [])

    def test_release_field(self):
        data = valid()
        data["release"] = {"android_plugins": "yes", "ads": True}
        self.assertEqual(self.errors(data), [
            "g.json:release.android_plugins must be true or false",
            "g.json:release.ads unknown field",
        ])
        data["release"] = {"android_plugins": True}
        self.assertEqual(self.errors(data), [])

    def test_playtest_difficulty(self):
        data = valid()
        data["playtest"].update(levels=0, difficulty={"random_max_win": 1.5, "other": 1})
        self.assertEqual(self.errors(data), [
            "g.json:playtest.levels must be >= 1",
            "g.json:playtest.difficulty.random_max_win must be between 0 and 1",
            "g.json:playtest.difficulty.greedy_min_win missing",
            "g.json:playtest.difficulty.other unknown field",
        ])

    def test_updated_not_before_created(self):
        data = valid()
        data["updated"] = "2026-11-01"
        self.assertEqual(self.errors(data), ["g.json:updated must not be before created"])

    def test_load_reports_bad_json_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "game.json"
            bad.write_text('{"schema": 1,\n')
            with self.assertRaises(manifest.ManifestError) as ctx:
                manifest.load(bad)
            self.assertIn(":line 2 invalid JSON", ctx.exception.errors[0])
            with self.assertRaises(manifest.ManifestError):
                manifest.load(Path(tmp) / "none.json")

    def test_cli(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(manifest.main([str(VALID)]), 0)
        self.assertEqual(out.getvalue(), "1/1 manifests valid\n")


if __name__ == "__main__":
    unittest.main()
