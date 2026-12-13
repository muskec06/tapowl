# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vendor kit/ into a game's project/addons/tapowl_kit/ and report changes (D-004).

Usage: python3 tools/kit_sync.py <game-id>... | --all
"""

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
ADDON = Path("project") / "addons" / "tapowl_kit"


def kit_version(kit=KIT):
    return (kit / "VERSION").read_text().strip()


def _files(folder):
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def sync(game_dir, kit=KIT):
    """Copy kit into the game; set kit_version in game.json if present.

    Returns a sorted list of "added|changed|removed <path>" lines.
    """
    game_dir = Path(game_dir)
    dest = game_dir / ADDON
    old, new = _files(dest), _files(kit)
    report = [f"added {p}" for p in new if p not in old]
    report += [f"changed {p}" for p in new if p in old and old[p] != new[p]]
    report += [f"removed {p}" for p in old if p not in new]
    if report:
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(kit, dest)
    manifest_path = game_dir / "game.json"
    if manifest_path.exists():
        data = json.loads(manifest_path.read_text())
        version = kit_version(kit)
        if data.get("kit_version") != version:
            data["kit_version"] = version
            manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
            report.append(f"kit_version {version}")
    return sorted(report)


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args == ["--all"]:
        dirs = sorted(p.parent for p in (ROOT / "games").glob("*/game.json"))
    elif args and not any(a.startswith("-") for a in args):
        dirs = [ROOT / "games" / a for a in args]
    else:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    for d in dirs:
        if not (d / "game.json").exists():
            print(f"{d.name}: no game.json", file=sys.stderr)
            return 1
        lines = sync(d)
        print(f"{d.name}: " + ("up to date" if not lines else f"{len(lines)} changes"))
        for line in lines:
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
