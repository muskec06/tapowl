# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check that a game may get a signed store build (the release workflow runs this first).

Usage: python3 tools/release_check.py <id> [--dry-run]
A store build needs: a store candidate (game.json release.android_plugins), stage
release (D-052) and a version code (from game.json version) not used before; used codes
are listed in games/<id>/store/releases.json {"version_codes": [...]}, which a session
updates after an upload (step 08). --dry-run (workflow check with a throwaway key and
test IDs) also allows stage demo. Prints the version code; exit 1 with the reasons.
"""

import argparse
import json
import sys
from pathlib import Path

import export_android
import manifest

ROOT = Path(__file__).resolve().parent.parent


def used_codes(game_dir):
    path = Path(game_dir) / "store" / "releases.json"
    if not path.exists():
        return []
    return [int(c) for c in json.loads(path.read_text()).get("version_codes", [])]


def problems(game_id, root=ROOT, dry_run=False):
    """(version code, [reasons it may not be built])."""
    game_dir = Path(root) / "games" / game_id
    data = manifest.load(game_dir / "game.json")
    code = export_android.version_code(data["version"])
    out = []
    if not export_android.uses_plugins(data):
        out.append(f"{game_id} is not a store candidate (stage.py {game_id} candidate)")
    allowed = ("demo", "release") if dry_run else ("release",)
    if data["stage"] not in allowed:
        out.append(f"{game_id} is at stage {data['stage']}, needs {' or '.join(allowed)} "
                   f"(stage.py {game_id} release --confirmed-by-user)")
    if code in used_codes(game_dir) and not dry_run:
        out.append(f"version code {code} ({data['version']}) was already uploaded; "
                   "raise version in game.json")
    return code, out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        code, bad = problems(args.id, dry_run=args.dry_run)
    except manifest.ManifestError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for line in bad:
        print(f"FAIL {line}", file=sys.stderr)
    if not bad:
        print(code)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
