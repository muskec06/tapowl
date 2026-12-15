# SPDX-License-Identifier: AGPL-3.0-or-later
"""Template contract (templates/README.md) for every built template.

Static checks run everywhere; the headless part scaffolds one game per template and runs
the gates a template must pass before a theme exists.
"""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

import godot
import levels
import newgame
import verify

REQUIRED = os.environ.get("TAPOWL_REQUIRE_GODOT") == "1"
ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
RULES_FUNCS = ("new_game", "legal_actions", "apply", "is_done", "result", "hint")
BASE_FILES = ("template.json", "project/rules/rules.gd", "project/i18n/en.po",
              "project/i18n/tr.po", "project/ui/palette.json", "tests/test_rules.gd") + tuple(
    f"project/scenes/{s}.{ext}" for s in ("menu", "level", "result") for ext in ("tscn", "gd"))
LEVEL_FILES = ("project/rules/solver.gd", "project/rules/levels.gd", "tests/web_plan.gd")
BASE_GATES = ["launch", "rules", "i18n", "size", "monetization", "input", "readability",
              "assets"]
LEVEL_GATES = ["solvable", "difficulty", "onboarding"]


def built():
    """Templates with scenes: the whole contract applies."""
    return sorted(p.name for p in TEMPLATES.iterdir()
                  if (p / "project" / "scenes" / "level.gd").is_file())


def in_progress():
    """Templates being built (rules first, scenes later): only the rules part applies."""
    return sorted(p.name for p in TEMPLATES.iterdir()
                  if (p / "project").is_dir() and p.name not in built())


def has_levels(name):
    return (TEMPLATES / name / "project" / "rules" / "generator.gd").exists()


def funcs(path):
    return set(re.findall(r"^(?:static )?func (\w+)\(", Path(path).read_text(), re.M))


class ContractTest(unittest.TestCase):
    def test_known_templates_are_built(self):
        self.assertIn("sort", built())
        self.assertIn("blank", built())

    def test_rules_part_of_templates_in_progress(self):
        for name in in_progress():
            with self.subTest(template=name):
                folder = TEMPLATES / name
                for rel in ("template.json", "project/rules/rules.gd", "project/i18n/en.po",
                            "project/i18n/tr.po", "tests/test_rules.gd"):
                    self.assertTrue((folder / rel).is_file(), rel)
                missing = set(RULES_FUNCS) - funcs(folder / "project/rules/rules.gd")
                self.assertFalse(missing, f"rules.gd lacks {sorted(missing)}")

    def test_files_and_functions(self):
        for name in built():
            with self.subTest(template=name):
                folder = TEMPLATES / name
                wanted = BASE_FILES + (LEVEL_FILES if has_levels(name) else ())
                for rel in wanted:
                    self.assertTrue((folder / rel).is_file(), rel)
                info = json.loads((folder / "template.json").read_text())
                self.assertTrue(info.get("description"))
                missing = set(RULES_FUNCS) - funcs(folder / "project/rules/rules.gd")
                self.assertFalse(missing, f"rules.gd lacks {sorted(missing)}")
                level = (folder / "project/scenes/level.gd").read_text()
                self.assertIn('Flow.goto("result"', level)
                if has_levels(name):
                    self.assertIn("generate", funcs(folder / "project/rules/generator.gd"))
                    self.assertIn("onboarding_target", funcs(folder / "project/scenes/level.gd"))

    def test_listed_art(self):
        for name in built():
            with self.subTest(template=name):
                folder = TEMPLATES / name
                listed = {a["path"] for a in json.loads(
                    (folder / "template.json").read_text()).get("assets", [])}
                for svg in (folder / "project").rglob("*.svg"):
                    self.assertIn(svg.relative_to(folder).as_posix(), listed)

    def test_levels_table_columns(self):
        rows = [{"level": 1, "steps": 3, "a": 1}, {"level": 2, "steps": 4, "b": 2}]
        self.assertEqual(levels.columns(rows), ["level", "steps", "a", "b"])
        self.assertIn("| 2 | 4 |  | 2 |", levels.table(rows))


class HeadlessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not godot.binary_path().exists():
            if REQUIRED:
                raise AssertionError(f"Godot missing at {godot.binary_path()}")
            raise unittest.SkipTest("Godot not installed; run tools/setup_godot.sh")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        (cls.root / "games").mkdir()
        for name in built():
            newgame.create(f"{name}-game", f"{name.title()} Game", name, root=cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_gates(self):
        for name in built():
            with self.subTest(template=name):
                gates = BASE_GATES + (LEVEL_GATES if has_levels(name) else [])
                out = []
                results = verify.verify(f"{name}-game", gates, root=self.root,
                                        out=_Lines(out))
                failed = {g: r for g, r in results.items() if r != "pass"}
                self.assertFalse(failed, "".join(out))

    def test_levels_dump(self):
        for name in filter(has_levels, built()):
            with self.subTest(template=name):
                rows = levels.dump(f"{name}-game", 5, root=self.root)
                self.assertEqual([r["level"] for r in rows], [1, 2, 3, 4, 5])
                self.assertTrue(all(isinstance(r.get("steps"), int) for r in rows), rows)


class _Lines:
    def __init__(self, sink):
        self.sink = sink

    def write(self, text):
        self.sink.append(text)

    def flush(self):
        pass


if __name__ == "__main__":
    unittest.main()
