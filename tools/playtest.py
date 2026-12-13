# SPDX-License-Identifier: AGPL-3.0-or-later
"""Play a game's rules headless with a bot; print one JSON line.

Usage: python3 tools/playtest.py <id> --bot random|idle|greedy [--episodes N]
       [--seed S] [--level L] [--max-steps M]
Defaults for episodes, seed and max steps come from game.json "playtest".
"""

import argparse
import json
import sys
from pathlib import Path

import godot
import manifest

ROOT = Path(__file__).resolve().parent.parent
RUNNER = "res://addons/tapowl_kit/bridge/runner.gd"
BOTS = ("random", "idle", "greedy")
PREFIX = "PLAYTEST "


class PlaytestError(Exception):
    pass


def parse(text):
    """Return the runner's result dict from Godot output; raise PlaytestError."""
    errors = godot.error_lines(text)
    if errors:
        raise PlaytestError("\n".join(errors[:5]))
    lines = [l for l in text.splitlines() if l.startswith(PREFIX)]
    if len(lines) != 1:
        raise PlaytestError(f"expected one {PREFIX.strip()} line, got {len(lines)}")
    return json.loads(lines[0][len(PREFIX):])


def run(game_id, bot, episodes=None, seed=None, level=1, max_steps=None, root=ROOT,
        timeout=300, log=None):
    if bot not in BOTS:
        raise PlaytestError(f"unknown bot {bot!r}; one of {', '.join(BOTS)}")
    if not godot.binary_path().exists():
        raise PlaytestError(f"Godot not found at {godot.binary_path()}; run tools/setup_godot.sh")
    game_dir = Path(root) / "games" / game_id
    play = manifest.load(game_dir / "game.json")["playtest"]
    args = ["--script", RUNNER, "--",
            "--bot", bot,
            "--episodes", str(episodes or play["episodes"]),
            "--seed", str(play["seed"] if seed is None else seed),
            "--level", str(level),
            "--max-steps", str(max_steps or play["max_steps"])]
    code, text = godot.run(args, project=game_dir / "project", timeout=timeout, log=log)
    if code != 0:
        raise PlaytestError(f"godot exit {code}: " + "\n".join(text.splitlines()[-5:]))
    return parse(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("--bot", required=True, choices=BOTS)
    parser.add_argument("--episodes", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--level", type=int, default=1)
    parser.add_argument("--max-steps", type=int)
    parser.add_argument("--log", default="build/logs/playtest.log")
    opts = parser.parse_args(argv)
    try:
        result = run(opts.id, opts.bot, opts.episodes, opts.seed, opts.level,
                     opts.max_steps, log=opts.log)
    except (PlaytestError, manifest.ManifestError) as exc:
        print(f"playtest: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
