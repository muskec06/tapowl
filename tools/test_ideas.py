# SPDX-License-Identifier: AGPL-3.0-or-later
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import ideas
import manifest

VALID = Path(__file__).resolve().parent / "fixtures" / "manifests" / "valid-game" / "game.json"

GOOD = """# Lantern Ferry
- Mechanic: sort lanterns by color onto ferries
- Template: sort
- Theme: a river town at dusk
- Hook: each ferry lights a new stretch of the river
- Monetization fit: rewarded hint when a ferry is stuck
- Risk: color-only play needs shapes too
"""
SCORES = {"originality": 4, "template_fit": 5, "hook": 4, "monetization": 4, "scope": 5,
          "store_safety": 5}


def reviewed(text, **scores):
    line = ideas.review_line({"scores": dict(SCORES, **scores)}, text, "2026-12-18")
    return text + line + "\n"


RAW = GOOD
GOOD = reviewed(RAW)


class ProblemsTest(unittest.TestCase):
    def test_good_idea(self):
        self.assertEqual(ideas.problems("0001-lantern-ferry.md", GOOD), [])

    def test_unreviewed_idea(self):
        self.assertEqual(ideas.problems("0001-a-b.md", RAW), [
            "not reviewed (docs/idea-rubric.md, then ideas.py review <file> record)"])

    def test_bad_name_and_slug(self):
        self.assertIn("name is not NNNN-<slug>.md", ideas.problems("lantern.md", GOOD))
        found = ideas.problems("0001-Lantern_Ferry.md", GOOD)
        self.assertTrue(any("is not a game id" in p for p in found), found)

    def test_each_field(self):
        for field in ideas.FIELDS:
            line = next(l for l in GOOD.splitlines() if l.startswith(f"- {field}:"))
            missing = RAW.replace(line + "\n", "")
            self.assertIn(f"missing field: {field}", ideas.problems("0001-a-b.md", missing))
            empty = RAW.replace(line, f"- {field}:")
            self.assertIn(f"empty field: {field}", ideas.problems("0001-a-b.md", empty))

    def test_template(self):
        for word in ("racing", "blank"):
            found = ideas.problems("0001-a-b.md", GOOD.replace("Template: sort", f"Template: {word}"))
            self.assertTrue(any(f"template '{word}'" in p for p in found), found)
        merge = reviewed(RAW.replace("Template: sort", "Template: merge (built)"))
        self.assertEqual(ideas.problems("0001-a-b.md", merge), [])
        self.assertEqual(ideas.template_of(GOOD), "sort")

    def test_title_and_length(self):
        self.assertIn("first line is not '# <working title>'",
                      ideas.problems("0001-a-b.md", GOOD.replace("# Lantern Ferry", "Lantern Ferry")))
        long = GOOD + "".join(f"note {n}\n" for n in range(10))
        self.assertTrue(any(p.startswith("18 lines") for p in ideas.problems("0001-a-b.md", long)))


class ReviewTest(unittest.TestCase):
    def test_pass_line(self):
        self.assertEqual(ideas.score_problems(SCORES), [])
        self.assertIn("score 21/30 < 22", ideas.score_problems(dict(SCORES, originality=3, template_fit=3, scope=3, store_safety=4)))
        self.assertIn("below 3: hook", ideas.score_problems(dict(SCORES, hook=2)))
        self.assertIn("store_safety below 4", ideas.score_problems(dict(SCORES, store_safety=3)))

    def test_failed_review_is_recorded_and_fails_check(self):
        text = reviewed(RAW, hook=2)
        self.assertIn("- Review: fail", text)
        self.assertTrue(ideas.problems("0001-a-b.md", text)[0].startswith("review failed"))

    def test_edit_after_review(self):
        edited = GOOD.replace("a river town at dusk", "a harbor town at dawn")
        self.assertEqual(ideas.problems("0001-a-b.md", edited),
                         ["idea changed after the review; review again"])

    def test_bad_answers(self):
        for answer in ("not json", "{}", '{"scores": {"hook": 4}}',
                       '{"scores": {"originality": 9, "template_fit": 5, "hook": 4, '
                       '"monetization": 4, "scope": 5, "store_safety": 5}}'):
            with self.assertRaises(ideas.IdeaError):
                ideas.review_line(answer, RAW)

    def test_record_replaces_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "0001-lantern-ferry.md"
            path.write_text(reviewed(RAW, hook=2))
            ideas.record(path, {"scores": SCORES}, "2026-12-19")
            text = path.read_text()
            self.assertEqual(text.count("- Review:"), 1)
            self.assertEqual(ideas.problems(path.name, text), [])


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "ideas").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text=GOOD):
        path = self.root / "ideas" / name
        path.write_text(text)
        return path

    def test_duplicate_number(self):
        self.write("0001-one.md")
        self.write("0001-two.md")
        self.write("README.md", "# not an idea")
        failed = ideas.check(ideas.idea_files(self.root))
        self.assertEqual(list(failed), ["0001-two.md"])
        self.assertIn("also used by 0001-one.md", failed["0001-two.md"][0])

    def test_cli(self):
        good = self.write("0002-good.md")
        bad = self.write("0003-bad.md", "# x\n")
        raw = self.write("0004-raw.md", RAW)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ideas.main(["check", str(good)]), 0)
            self.assertEqual(ideas.main(["check", str(good), str(bad)]), 1)
            self.assertEqual(ideas.main(["review", str(raw), "record", json.dumps({"scores": SCORES})]), 0)
        self.assertIn("FAIL idea 0003-bad.md: missing field: Mechanic", out.getvalue())
        self.assertIn("- Review: pass 27/30", raw.read_text())

    def test_real_queue_passes(self):
        self.assertEqual(ideas.check(ideas.idea_files()), {})


class StartTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "ideas").mkdir()
        (self.root / "games").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text=GOOD):
        path = self.root / "ideas" / name
        path.write_text(text)
        return path

    def test_start_creates_game_and_removes_idea(self):
        path = self.write("0001-lantern-ferry.md")
        self.assertEqual(ideas.resolve("idea:0001-lantern-ferry.md", self.root), path)
        game_dir = ideas.start(path, self.root, today="2026-12-18")
        data = manifest.load(game_dir / "game.json")
        self.assertEqual((data["id"], data["title"], data["template"], data["theme"], data["stage"]),
                         ("lantern-ferry", "Lantern Ferry", "sort", "a river town at dusk", "brief"))
        self.assertEqual((game_dir / "design" / "idea.md").read_text(), GOOD)
        self.assertFalse(path.exists())
        self.assertIn("lantern-ferry", (self.root / "games" / "REGISTRY.md").read_text())
        clash = self.write("0002-lantern-ferry.md")
        with self.assertRaisesRegex(ideas.IdeaError, "already exists"):
            ideas.start(clash, self.root)
        self.assertTrue(clash.exists())

    def test_refuses_unreviewed_idea(self):
        path = self.write("0001-lantern-ferry.md", RAW)
        with self.assertRaisesRegex(ideas.IdeaError, "not reviewed"):
            ideas.start(path, self.root)
        self.assertFalse((self.root / "games" / "lantern-ferry").exists())

    def test_template_limit(self):
        for gid, day in (("one-a", "2026-12-01"), ("one-b", "2026-12-02")):
            folder = self.root / "games" / gid
            folder.mkdir()
            data = json.loads(VALID.read_text())
            data.update(id=gid, created=day, updated=day, template="sort")
            (folder / "game.json").write_text(json.dumps(data))
        path = self.write("0001-lantern-ferry.md")
        with self.assertRaisesRegex(ideas.IdeaError, "D-016"):
            ideas.start(path, self.root)
        self.assertEqual(ideas.start(path, self.root, force=True).name, "lantern-ferry")


if __name__ == "__main__":
    unittest.main()
