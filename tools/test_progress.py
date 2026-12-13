# SPDX-License-Identifier: AGPL-3.0-or-later
import unittest
from pathlib import Path

import progress

SAMPLE = """# Status

**Next step:** phase-0/02-manifest-registry

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation | active |
| 1 | Kit | pending |

## Phase 0 — Foundation

| Step | Status | Commit |
| --- | --- | --- |
| [01-toolchain](steps/phase-0/01-toolchain.md) | done | abc1234 |
| [02-manifest-registry](steps/phase-0/02-manifest-registry.md) | partial | |
| [03-scaffold](steps/phase-0/03-scaffold.md) | pending | |
"""


class ProgressTest(unittest.TestCase):
    def test_parse(self):
        next_step, phases, steps = progress.parse(SAMPLE)
        self.assertEqual(next_step, "phase-0/02-manifest-registry")
        self.assertEqual(phases, [("0 Foundation", "active"), ("1 Kit", "pending")])
        self.assertEqual(
            steps,
            [("01-toolchain", "done"), ("02-manifest-registry", "partial"), ("03-scaffold", "pending")],
        )

    def test_summary(self):
        text = progress.summary(SAMPLE)
        self.assertIn("current phase steps: 1/3 done", text)
        self.assertIn("partial: 02-manifest-registry", text)

    def test_real_status_has_next_step(self):
        status = Path(progress.ROOT) / "docs" / "STATUS.md"
        next_step, phases, steps = progress.parse(status.read_text(encoding="utf-8"))
        self.assertTrue(next_step)
        self.assertTrue(phases)
        self.assertTrue(steps)


if __name__ == "__main__":
    unittest.main()
