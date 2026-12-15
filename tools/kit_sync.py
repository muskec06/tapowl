# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vendor kit/ into a game's project/addons/tapowl_kit/ and report changes (D-004).

Usage: python3 tools/kit_sync.py <game-id>... | --all
"""

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / "kit"
ADDON = Path("project") / "addons" / "tapowl_kit"
KIT_PREFIX = "res://addons/tapowl_kit/"
# Kit files only gates and tests use: kept out of exported games (export presets).
EXPORT_EXCLUDE = ("addons/tapowl_kit/bridge/*", "addons/tapowl_kit/tests/*")
SECTION = re.compile(r"^\[([^\]]+)\]\s*$")


def kit_version(kit=KIT):
    return (kit / "VERSION").read_text().strip()


def _files(folder):
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def kit_autoloads(kit=KIT):
    path = kit / "autoloads.json"
    if not path.exists():
        return []
    return [(a["name"], a["path"]) for a in json.loads(path.read_text())["autoloads"]]


def ensure_autoloads(project_file, autoloads):
    """Make the [autoload] section list the kit autoloads first, in order.

    Non-kit autoloads are kept after them; kit autoloads no longer listed are
    dropped. Returns report lines ("autoload <name>") when the file changed.
    """
    text = Path(project_file).read_text()
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == "[autoload]"), None)
    existing = []
    if start is not None:
        end = next((i for i in range(start + 1, len(lines)) if SECTION.match(lines[i])),
                   len(lines))
        existing = [l for l in lines[start + 1:end] if l.strip()]
        del lines[start:end]
    else:
        start = len(lines)
    wanted = [f'{name}="*{path}"' for name, path in autoloads]
    names = {name for name, _ in autoloads}
    others = [l for l in existing
              if l.split("=", 1)[0] not in names and KIT_PREFIX not in l]
    body = wanted + others
    if body == existing:
        return []
    block = ["[autoload]", ""] + body + [""] if body else []
    while start > 0 and not lines[start - 1].strip():
        start -= 1
    lines[start:start] = [""] + block if block else []
    Path(project_file).write_text("\n".join(lines).rstrip("\n") + "\n")
    return [f"autoload {name}" for name, _ in autoloads if f'{name}="*' not in "\n".join(existing)]


def ensure_export_filter(presets_file, patterns=EXPORT_EXCLUDE):
    """Add the kit patterns to every preset's exclude_filter; keep the game's own patterns.
    Returns ["export filter"] when the file changed."""
    text = Path(presets_file).read_text()

    def merge(match):
        own = [p.strip() for p in match.group(1).split(",") if p.strip()]
        return 'exclude_filter="' + ", ".join(own + [p for p in patterns if p not in own]) + '"'

    new = re.sub(r'^exclude_filter="([^"]*)"', merge, text, flags=re.M)
    if new == text:
        return []
    Path(presets_file).write_text(new)
    return ["export filter"]


def monetization_text(money):
    return json.dumps(money, indent=2, sort_keys=True) + "\n"


def write_monetization(game_dir, money):
    """Write project/monetization.json (runtime copy of game.json); True if changed."""
    path = Path(game_dir) / "project" / "monetization.json"
    text = monetization_text(money)
    if path.exists() and path.read_text() == text:
        return False
    path.write_text(text)
    return True


def sync(game_dir, kit=KIT):
    """Copy kit into the game, register its autoloads, write project/monetization.json
    from game.json and set kit_version.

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
    project_file = game_dir / "project" / "project.godot"
    if project_file.exists():
        changes = ensure_autoloads(project_file, kit_autoloads(kit))
        report += changes or []
    presets_file = game_dir / "project" / "export_presets.cfg"
    if presets_file.exists():
        report += ensure_export_filter(presets_file)
    manifest_path = game_dir / "game.json"
    if manifest_path.exists():
        data = json.loads(manifest_path.read_text())
        if "monetization" in data and (game_dir / "project").is_dir():
            if write_monetization(game_dir, data["monetization"]):
                report.append("monetization.json")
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
