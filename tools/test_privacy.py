# SPDX-License-Identifier: AGPL-3.0-or-later
"""Privacy pages and data safety answers (phase-7/07); no Godot needed."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import export_web
import privacy

ROOT = Path(__file__).resolve().parent.parent


def fake_root(tmp, money=None, publisher=True):
    root = Path(tmp)
    game = root / "games" / "patchwork"
    game.mkdir(parents=True)
    data = json.loads((ROOT / "games/patchwork/game.json").read_text())
    if money is not None:
        data["monetization"] = money
    (game / "game.json").write_text(json.dumps(data))
    (game / "store").mkdir()
    shutil.copy(ROOT / "games/patchwork/store/listing.json", game / "store" / "listing.json")
    (root / "docs").mkdir()
    if publisher:
        shutil.copy(ROOT / "docs/publisher.json", root / "docs" / "publisher.json")
    return root, game


class PrivacyTest(unittest.TestCase):
    def test_patchwork_pages(self):
        pages = privacy.render(ROOT / "games/patchwork")
        pub = privacy.publisher()
        self.assertEqual(set(pages), {"en", "tr"})
        self.assertIn("Patchwork — Privacy policy", pages["en"])
        self.assertIn("Yamalı Yorgan — Gizlilik politikası", pages["tr"])
        self.assertIn("asks whether you are under 18", pages["en"])  # D-067
        self.assertIn("18 yaşından küçük olup olmadığınızı", pages["tr"])
        for page in pages.values():
            self.assertIn(f"mailto:{pub['email']}", page)
            self.assertIn("AdMob", page)
            self.assertIn("Google Play", page)
        self.assertEqual(privacy.problems(ROOT / "games/patchwork"), [])

    def test_sections_follow_monetization(self):
        self.assertEqual(privacy.sections({"monetization": {"rewarded": [], "products": []}}),
                         ["device", "web", "kids", "change"])
        self.assertEqual(privacy.sections({"monetization": {"interstitial": {"first_level": 5}}}),
                         ["device", "ads", "web", "kids", "change"])
        self.assertEqual(privacy.sections({"monetization": {"products": [{"id": "x"}]}}),
                         ["device", "buy", "web", "kids", "change"])

    def test_missing_publisher_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, game = fake_root(tmp, publisher=False)
            self.assertIn("publisher.json missing", privacy.problems(game, root)[0])
            (root / "docs" / "publisher.json").write_text(json.dumps({"name": "x", "email": " "}))
            self.assertIn("email", privacy.problems(game, root)[0])

    def test_write_and_site_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, game = fake_root(tmp)
            out = Path(tmp) / "site" / "patchwork" / "privacy"
            privacy.write(game, out, root)
            self.assertTrue((out / "index.html").exists() and (out / "tr" / "index.html").exists())
            self.assertIn('href="tr/"', (out / "index.html").read_text())
        index = export_web.index_page([{"id": "patchwork", "title": "Patchwork", "template": "block",
                                        "stage": "demo", "privacy": True}])
        self.assertIn('href="patchwork/privacy/"', index)

    def test_data_safety_covers_plugins(self):
        self.assertEqual(privacy.plugin_gaps(), [])
        for answers in privacy.DATA_SAFETY.values():
            self.assertTrue(answers["collected"] and answers["purposes"])

    def test_release_doc_lists_data_safety(self):
        text = (ROOT / "docs/RELEASE.md").read_text()
        for answers in privacy.DATA_SAFETY.values():
            self.assertIn(answers["sdk"], text)


if __name__ == "__main__":
    unittest.main()
