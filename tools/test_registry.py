# SPDX-License-Identifier: AGPL-3.0-or-later
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import ideas
import manifest
import registry

VALID = Path(__file__).resolve().parent / "fixtures" / "manifests" / "valid-game" / "game.json"


def game(gid, stage="brief", state="active", created="2026-12-01", template="sort", gates=None):
    data = json.loads(VALID.read_text())
    data.update(id=gid, stage=stage, state=state, created=created, updated=created,
                template=template)
    data.pop("gates")
    if gates:
        data["gates"] = gates
    return data


class RepoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "games").mkdir()
        (self.root / "ideas").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, data):
        folder = self.root / "games" / data["id"]
        folder.mkdir()
        (folder / "game.json").write_text(json.dumps(data))

    def idea(self, name, template, extra=True):
        text = f"# x\n- Mechanic: m\n- Template: {template}\n"
        if extra:
            text += "- Theme: t\n- Hook: h\n- Monetization fit: f\n- Risk: r\n"
            scores = dict.fromkeys(ideas.CRITERIA, 4)
            text += ideas.review_line({"scores": scores}, text, "2026-12-18") + "\n"
        (self.root / "ideas" / name).write_text(text)


class BuildTest(RepoTest):
    def test_empty_games_gives_header_only(self):
        self.assertEqual(registry.build(self.root), registry.HEADER)
        self.assertEqual((self.root / "games" / "REGISTRY.md").read_text(), registry.HEADER)

    def test_real_registry_is_current(self):
        real = registry.ROOT / "games" / "REGISTRY.md"
        self.assertEqual(real.read_text(), registry.render(registry.load_games()))

    def test_rows_sorted_with_gates_and_state(self):
        self.add(game("zeta", "polish", gates={"launch": "pass", "rules": "fail"}))
        self.add(game("alpha", "greybox", state="partial"))
        rows = registry.build(self.root)[len(registry.HEADER):].splitlines()
        self.assertEqual(rows, [
            "| alpha | sort | greybox (partial) | - | 2026-12-01 |",
            "| zeta | sort | polish | 1/14 pass; fail: rules | 2026-12-01 |",
        ])

    def test_invalid_manifest_fails_build(self):
        bad = game("bad")
        bad["stage"] = "beta"
        self.add(bad)
        with self.assertRaises(manifest.ManifestError) as ctx:
            registry.build(self.root)
        self.assertIn("game.json:stage must be one of", ctx.exception.errors[0])


class NextTest(RepoTest):
    def pick(self):
        return registry.pick_next(registry.load_games(self.root), registry.list_ideas(self.root))

    def test_order(self):
        self.idea("0002-later.md", "block")
        self.idea("0001-first.md", "sort")
        self.assertEqual(self.pick(), "idea:0001-first.md")
        self.add(game("shipped", "demo"))
        self.add(game("paused", "polish", state="paused", template="block"))
        self.assertEqual(self.pick(), "idea:0001-first.md")
        self.add(game("young", "brief", created="2026-12-05"))
        self.add(game("old", "content", created="2026-12-03"))
        self.add(game("older", "content", created="2026-12-02"))
        self.assertEqual(self.pick(), "older")
        self.add(game("half", "brief", state="partial"))
        self.assertEqual(self.pick(), "half")

    def test_template_rotation(self):
        self.idea("0001-sort-again.md", "sort")
        self.idea("0002-unknown.md", "racing")
        self.idea("0003-merge.md", "merge")
        self.add(game("g-a", "demo", created="2026-12-01", template="block"))
        self.add(game("g-b", "demo", created="2026-12-02", template="sort"))
        self.assertEqual(self.pick(), "idea:0001-sort-again.md")
        self.add(game("g-c", "demo", created="2026-12-03", template="sort"))
        self.assertEqual(self.pick(), "idea:0003-merge.md")

    def test_none(self):
        self.assertEqual(self.pick(), "none")

    def test_failing_idea_is_skipped(self):
        self.idea("0001-broken.md", "sort", extra=False)
        self.idea("0002-good.md", "block")
        skipped = {}
        queue = registry.list_ideas(self.root, skipped)
        self.assertEqual([name for name, _ in queue], ["0002-good.md"])
        self.assertIn("missing field: Theme", skipped["0001-broken.md"])
        self.assertEqual(self.pick(), "idea:0002-good.md")

    def test_real_idea_queue_parses(self):
        for name, template in registry.list_ideas():
            self.assertIsNotNone(template, name)


class ChangedTest(RepoTest):
    def test_changed_ids(self):
        paths = ["games/a/game.json", "games/a/project/x.gd", "games/gone/game.json",
                 "games/REGISTRY.md", "tools/x.py", "games/b/STATUS.md"]
        self.assertEqual(registry.changed_ids(paths, {"a", "b"}), ["a", "b"])

    def test_changed_with_git(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        git("init", "-q")
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "a")
        self.add(game("fresh"))
        git("add", "-A")
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "b")
        self.assertEqual(registry.changed("HEAD~1", self.root), ["fresh"])
        self.assertEqual(registry.changed("HEAD", self.root), [])


if __name__ == "__main__":
    unittest.main()
