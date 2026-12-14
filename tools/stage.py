# SPDX-License-Identifier: AGPL-3.0-or-later
"""Advance a game to its next stage when the current stage's gates pass.

Usage: python3 tools/stage.py <id> advance
Runs verify with the gates of the current stage (recording results in game.json); on
success sets the next stage and updated date, marks the stage done in the game's
STATUS.md and regenerates games/REGISTRY.md. demo → release is the user's decision
and is never done here.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

import manifest
import registry
import verify

ROOT = Path(__file__).resolve().parent.parent
MANUAL = {"demo"}  # leaving these stages needs the user (store release)


class StageError(Exception):
    pass


def advance(game_id, root=ROOT, today=None, out=sys.stdout):
    """Run the stage gates; on success move to the next stage and return it."""
    root = Path(root)
    game_dir = root / "games" / game_id
    data = manifest.load(game_dir / "game.json")
    stage = data["stage"]
    if stage in MANUAL or stage == manifest.STAGES[-1]:
        raise StageError(f"{game_id} is at {stage}; the next stage is the user's decision")
    if data["state"] == "paused":
        raise StageError(f"{game_id} is paused")
    results = verify.verify(game_id, verify.STAGE_GATES[stage], root=root, record=True, out=out)
    failed = [g for g, r in results.items() if r != "pass"]
    if failed:
        raise StageError(f"{game_id} stays at {stage}: {', '.join(failed)} failed")
    nxt = manifest.STAGES[manifest.STAGES.index(stage) + 1]
    path = game_dir / "game.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["stage"] = nxt
    data["updated"] = today or datetime.date.today().isoformat()
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest.load(path)
    status = game_dir / "STATUS.md"
    if status.exists():
        text = status.read_text(encoding="utf-8")
        status.write_text(text.replace(f"| {stage} | pending |", f"| {stage} | done |", 1),
                          encoding="utf-8")
    registry.build(root)
    return nxt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("action", choices=("advance",))
    args = parser.parse_args(argv)
    try:
        nxt = advance(args.id)
    except (StageError, manifest.ManifestError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.id} → {nxt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
