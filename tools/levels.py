# SPDX-License-Identifier: AGPL-3.0-or-later
"""Dump a game's generated levels as a table for review.

Usage: python3 tools/levels.py <id> --dump N
Runs the game's res://rules/generator.gd headless (templates that have one; columns come
from its summary(level, generated) or its scalar values) and writes
the table to build/logs/<id>-levels.md under the game folder; prints the path and a summary.
"""
import argparse
import json
import sys
from pathlib import Path

import godot

ROOT = Path(__file__).resolve().parent.parent
DUMP = Path(__file__).resolve().parent.parent / "kit" / "bridge" / "levels_dump.gd"


class LevelsError(Exception):
    pass


def dump(game_id, count, root=ROOT, timeout=600):
    """Return a list of row dicts for levels 1..count."""
    game = root / "games" / game_id
    project = game / "project"
    if not (project / "rules" / "generator.gd").exists():
        raise LevelsError(f"{game_id} has no rules/generator.gd")
    script = project / "addons" / "tapowl_kit" / "bridge" / "levels_dump.gd"
    if not script.exists():
        raise LevelsError(f"{game_id}: kit bridge levels_dump.gd missing (run kit_sync)")
    godot.run(["--import"], project, timeout=timeout)
    code, text = godot.run(["--script", "res://addons/tapowl_kit/bridge/levels_dump.gd",
                            "--", "--count", str(count)], project, timeout=timeout)
    rows = [json.loads(line[len("LEVEL "):]) for line in text.splitlines()
            if line.startswith("LEVEL ")]
    errors = godot.error_lines(text)
    if code != 0 or errors or len(rows) != count:
        raise LevelsError(f"dump failed (code {code}): {errors[:3] or text[-400:]}")
    return rows


def columns(rows):
    """Row keys in first-seen order (the bridge puts "level" first)."""
    out = []
    for r in rows:
        out += [k for k in r if k not in out]
    return out


def table(rows):
    cols = columns(rows)
    lines = ["| " + " | ".join(cols) + " |", "|" + " --- |" * len(cols)]
    for r in rows:
        lines.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("--dump", type=int, default=30, metavar="N")
    args = parser.parse_args(argv)
    try:
        rows = dump(args.id, args.dump)
    except LevelsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    out = ROOT / "games" / args.id / "build" / "logs" / f"{args.id}-levels.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(table(rows), encoding="utf-8")
    if any("steps" not in r for r in rows):
        print("error: generator rows have no steps", file=sys.stderr)
        return 1
    steps = [r["steps"] for r in rows]
    rising = all(b >= a for a, b in zip(steps, steps[1:]))
    print(f"{out}\n{len(rows)} levels, steps {steps[0]}..{steps[-1]}, "
          f"{'never drop' if rising else 'DROP'}")
    return 0 if rising else 1


if __name__ == "__main__":
    sys.exit(main())
