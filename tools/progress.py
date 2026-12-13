# SPDX-License-Identifier: AGPL-3.0-or-later
"""Print a short progress summary from docs/STATUS.md."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUSES = ("done", "partial", "pending", "active")
ROW = re.compile(r"^\|(.+)\|\s*$")


def parse(text):
    """Return (next_step, phases, steps) parsed from STATUS.md text.

    phases and steps are lists of (name, status).
    """
    next_step = ""
    found = re.search(r"\*\*Next step:\*\*\s*(.+)", text)
    if found:
        next_step = found.group(1).strip()

    phases, steps = [], []
    section = ""
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        row = ROW.match(line)
        if not row:
            continue
        cells = [cell.strip() for cell in row.group(1).split("|")]
        if section == "Phases" and len(cells) >= 3 and cells[2] in STATUSES:
            phases.append((f"{cells[0]} {cells[1]}", cells[2]))
        elif section.startswith("Phase ") and len(cells) >= 2 and cells[1] in STATUSES:
            name = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cells[0])
            steps.append((name, cells[1]))
    return next_step, phases, steps


def summary(text):
    next_step, phases, steps = parse(text)
    done_phases = sum(1 for _, status in phases if status == "done")
    done_steps = sum(1 for _, status in steps if status == "done")
    partial = [name for name, status in steps if status == "partial"]
    lines = [
        f"phases: {done_phases}/{len(phases)} done",
        f"current phase steps: {done_steps}/{len(steps)} done",
        f"next: {next_step or 'none'}",
    ]
    if partial:
        lines.append("partial: " + ", ".join(partial))
    return "\n".join(lines)


def main():
    status = ROOT / "docs" / "STATUS.md"
    if not status.is_file():
        print("docs/STATUS.md not found", file=sys.stderr)
        return 1
    print(summary(status.read_text(encoding="utf-8")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
