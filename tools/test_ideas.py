# SPDX-License-Identifier: AGPL-3.0-or-later
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import ideas

GOOD = """# Lantern Ferry
- Mechanic: sort lanterns by color onto ferries
- Template: sort
- Theme: a river town at dusk
- Hook: each ferry lights a new stretch of the river
- Monetization fit: rewarded hint when a ferry is stuck
- Risk: color-only play needs shapes too
"""


class ProblemsTest(unittest.TestCase):
    def test_good_idea(self):
        self.assertEqual(ideas.problems("0001-lantern-ferry.md", GOOD), [])

    def test_bad_name_and_slug(self):
        self.assertIn("name is not NNNN-<slug>.md", ideas.problems("lantern.md", GOOD))
        found = ideas.problems("0001-Lantern_Ferry.md", GOOD)
        self.assertTrue(any("is not a game id" in p for p in found), found)

    def test_each_field(self):
        for field in ideas.FIELDS:
            line = next(l for l in GOOD.splitlines() if l.startswith(f"- {field}:"))
            missing = GOOD.replace(line + "\n", "")
            self.assertIn(f"missing field: {field}", ideas.problems("0001-a-b.md", missing))
            empty = GOOD.replace(line, f"- {field}:")
            self.assertIn(f"empty field: {field}", ideas.problems("0001-a-b.md", empty))

    def test_template(self):
        for word in ("racing", "blank"):
            found = ideas.problems("0001-a-b.md", GOOD.replace("Template: sort", f"Template: {word}"))
            self.assertTrue(any(f"template '{word}'" in p for p in found), found)
        self.assertEqual(ideas.problems("0001-a-b.md", GOOD.replace("Template: sort", "Template: merge (built)")), [])
        self.assertEqual(ideas.template_of(GOOD), "sort")

    def test_title_and_length(self):
        self.assertIn("first line is not '# <working title>'",
                      ideas.problems("0001-a-b.md", GOOD.replace("# Lantern Ferry", "Lantern Ferry")))
        long = GOOD + "".join(f"note {n}\n" for n in range(10))
        self.assertTrue(any(p.startswith("17 lines") for p in ideas.problems("0001-a-b.md", long)))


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
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ideas.main(["check", str(good)]), 0)
            self.assertEqual(ideas.main(["check", str(good), str(bad)]), 1)
        self.assertIn("FAIL idea 0003-bad.md: missing field: Mechanic", out.getvalue())

    def test_real_queue_passes(self):
        self.assertEqual(ideas.check(ideas.idea_files()), {})


if __name__ == "__main__":
    unittest.main()
