# SPDX-License-Identifier: AGPL-3.0-or-later
"""Advance a game to its next stage when the current stage's gates pass.

Usage: python3 tools/stage.py <id> advance
       python3 tools/stage.py <id> todo [--no-gates]
       python3 tools/stage.py <id> release --confirmed-by-user
Runs verify with the gates of the current stage (recording results in game.json); on
success sets the next stage and updated date, marks the stage done in the game's
STATUS.md and regenerates games/REGISTRY.md. demo → release is the user's decision
and is never done here. `todo` prints the current stage's section of docs/GAME_STEPS.md
and the gates the next advance would fail, changing nothing. `release` moves a game from
demo to release only when the user confirmed it (D-010, docs/RELEASE.md) and all its
gates pass.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

import manifest
import registry
import verify

ROOT = Path(__file__).resolve().parent.parent
MANUAL = {"demo"}  # leaving these stages needs the user (store release)
RUNBOOK = Path("docs") / "GAME_STEPS.md"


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
    _move(root, game_id, stage, nxt, today)
    return nxt


def release(game_id, root=ROOT, confirmed=False, today=None, out=sys.stdout):
    """demo -> release, only with the user's confirmation and all gates passing."""
    if not confirmed:
        raise StageError("release is the user's decision (D-010); pass --confirmed-by-user "
                         "only after the user chose this game")
    root = Path(root)
    data = manifest.load(root / "games" / game_id / "game.json")
    if data["stage"] != "demo":
        raise StageError(f"{game_id} is at {data['stage']}; only a demo game can be released")
    results = verify.verify(game_id, verify.STAGE_GATES["demo"], root=root, record=True, out=out)
    failed = [g for g, r in results.items() if r != "pass"]
    if failed:
        raise StageError(f"{game_id} stays at demo: {', '.join(failed)} failed")
    _move(root, game_id, "demo", "release", today)
    return "release"


def candidate(game_id, root=ROOT, confirmed=False, today=None):
    """Mark a demo or release game as a store candidate: its Android builds carry the
    pinned ad and billing plugins (D-054). The user chooses candidates (D-052)."""
    if not confirmed:
        raise StageError("store candidates are the user's choice (D-052); pass "
                         "--confirmed-by-user only after the user chose this game")
    root = Path(root)
    path = root / "games" / game_id / "game.json"
    data = manifest.load(path)
    if data["stage"] not in ("demo", "release"):
        raise StageError(f"{game_id} is at {data['stage']}; only demo or release games")
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["release"] = {"android_plugins": True}
    raw["updated"] = today or datetime.date.today().isoformat()
    path.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    manifest.load(path)
    registry.build(root)
    return "candidate"


def _move(root, game_id, stage, nxt, today):
    game_dir = root / "games" / game_id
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


def checklist(stage, root=ROOT):
    """The `## <stage>` section of docs/GAME_STEPS.md (without its heading)."""
    text = (Path(root) / RUNBOOK).read_text(encoding="utf-8")
    found = re.search(rf"^## {re.escape(stage)}\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not found:
        raise StageError(f"{RUNBOOK} has no section for stage {stage}")
    return found.group(1).strip()


def todo(game_id, root=ROOT, run_gates=True, out=sys.stdout):
    """Print the stage checklist and, when run_gates, the failing gates; return them."""
    root = Path(root)
    data = manifest.load(root / "games" / game_id / "game.json")
    stage = data["stage"]
    print(f"{game_id}: stage {stage}, state {data['state']}", file=out)
    print(checklist(stage, ROOT if not (root / RUNBOOK).exists() else root), file=out)
    if not run_gates:
        return []
    if stage in MANUAL or stage == manifest.STAGES[-1]:
        print(f"{stage}: next stage is the user's decision; no gates to run", file=out)
        return []
    print(f"gates for advance: {', '.join(verify.STAGE_GATES[stage])}", file=out)
    results = verify.verify(game_id, verify.STAGE_GATES[stage], root=root, record=False, out=out)
    failed = [g for g, r in results.items() if r != "pass"]
    print(f"still failing: {', '.join(failed) or 'none (ready to advance)'}", file=out)
    return failed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("action", choices=("advance", "todo", "release", "candidate"))
    parser.add_argument("--no-gates", action="store_true", help="todo: checklist only")
    parser.add_argument("--confirmed-by-user", action="store_true",
                        help="release, candidate: the user chose this game for the stores")
    args = parser.parse_args(argv)
    try:
        if args.action == "todo":
            todo(args.id, run_gates=not args.no_gates)
            return 0
        if args.action == "release":
            nxt = release(args.id, confirmed=args.confirmed_by_user)
        elif args.action == "candidate":
            nxt = candidate(args.id, confirmed=args.confirmed_by_user)
        else:
            nxt = advance(args.id)
    except (StageError, manifest.ManifestError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"{args.id} → {nxt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
