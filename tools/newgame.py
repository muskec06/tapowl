# SPDX-License-Identifier: AGPL-3.0-or-later
"""Create a new game folder from a template.

Usage: python3 tools/newgame.py <id> --title "Title" --template <name> [--theme "..."]

Creates games/<id>/ with game.json, STATUS.md, assets.json, design/, store/,
tests/ and project/ (project.godot, export presets, rules/, scenes/, i18n/, the
vendored kit), then regenerates games/REGISTRY.md.
"""

import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path

import assets as asset_check
import kit_sync
import manifest
import registry

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
BASE = ROOT / "tools" / "scaffold"
TEXT_SUFFIXES = {".godot", ".cfg", ".gd", ".tscn", ".po", ".md", ".json", ".csv"}
VIEWPORT = {"width": 720, "height": 1280, "orientation": "portrait"}


class ScaffoldError(Exception):
    pass


def godot_minor():
    version = json.loads((ROOT / "tools" / "godot-version.json").read_text())["version"]
    return ".".join(version.split("-")[0].split(".")[:2])


def default_manifest(game_id, title, template, theme, today):
    return {
        "schema": manifest.SCHEMA,
        "id": game_id,
        "title": title,
        "template": template,
        "theme": theme,
        "stage": "brief",
        "state": "active",
        "created": today,
        "updated": today,
        "version": "0.1.0",
        "kit_version": kit_sync.kit_version(),
        "locales": list(manifest.REQUIRED_LOCALES),
        "viewport": dict(VIEWPORT),
        "playtest": {"episodes": 50, "max_steps": 500, "seed": 1, "levels": 3,
                     "difficulty": {"random_max_win": 0.3, "greedy_min_win": 0.9}},
        "monetization": {
            "rewarded": ["hint", "undo"],
            "interstitial": {"first_level": 5, "every_levels": 3},
            "products": [{"id": "remove_ads", "type": "non_consumable", "price_usd": 2.99}],
        },
    }


def _merge(base, extra):
    """Deep-merge dict extra into base (in place)."""
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value


def _copy_tree(src, dest, values):
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        target = dest / path.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
            for key, value in values.items():
                text = text.replace("{{" + key + "}}", str(value))
            target.write_text(text, encoding="utf-8")
        else:
            shutil.copy2(path, target)


def create(game_id, title, template, theme=None, root=ROOT, today=None):
    """Create games/<id>/ under root; return its path. Raise ScaffoldError."""
    if not manifest.SLUG.match(game_id):
        raise ScaffoldError(f"id {game_id!r} must be a lowercase slug")
    template_dir = TEMPLATES / template
    if template not in manifest.TEMPLATES or not template_dir.is_dir():
        built = sorted(p.name for p in TEMPLATES.iterdir() if (p / "project").is_dir())
        raise ScaffoldError(f"template {template!r} not available; built: {', '.join(built)}")
    game_dir = Path(root) / "games" / game_id
    if game_dir.exists():
        raise ScaffoldError(f"{game_dir} already exists")

    today = today or datetime.date.today().isoformat()
    data = default_manifest(game_id, title, template,
                            theme or "to be chosen at the brief stage", today)
    template_info = {}
    overrides = template_dir / "template.json"
    if overrides.exists():
        template_info = json.loads(overrides.read_text())
        _merge(data, template_info.get("manifest", {}))
    errors = manifest.validate(data, "game.json", game_id)
    if errors:
        raise ScaffoldError("\n".join(errors))
    orientation = 1 if VIEWPORT["orientation"] == "portrait" else 0
    values = {
        "ID": game_id, "TITLE": title.replace('"', "'"), "TEMPLATE": template,
        "PACKAGE": game_id.replace("-", "_"), "GODOT_MINOR": godot_minor(),
        "WIDTH": VIEWPORT["width"], "HEIGHT": VIEWPORT["height"],
        "ORIENTATION": orientation, "KIT_VERSION": data["kit_version"],
    }
    try:
        _copy_tree(BASE, game_dir, values)
        for part in ("project", "tests"):
            if (template_dir / part).is_dir():
                _copy_tree(template_dir / part, game_dir / part, values)
        for folder in ("design", "store", "tests"):
            (game_dir / folder).mkdir(exist_ok=True)
            if not any((game_dir / folder).iterdir()):
                (game_dir / folder / ".gitkeep").write_text("")
        (game_dir / "game.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        if template_info.get("style"):  # template colors and contrast pairs
            style_path = game_dir / "design" / "style.json"
            sheet = json.loads(style_path.read_text())
            sheet["colors"].update(template_info["style"].get("colors", {}))
            sheet["contrast"] += template_info["style"].get("contrast", [])
            style_path.write_text(json.dumps(sheet, indent=2, ensure_ascii=False) + "\n")
        if template_info.get("assets"):
            assets_path = game_dir / "assets.json"
            assets = json.loads(assets_path.read_text())
            assets["assets"].extend(template_info["assets"])
            assets_path.write_text(json.dumps(assets, indent=2, ensure_ascii=False) + "\n")
        asset_check.fix_checksums(game_dir)
        kit_sync.sync(game_dir)
        manifest.load(game_dir / "game.json")
    except Exception:
        shutil.rmtree(game_dir, ignore_errors=True)
        raise
    registry.build(Path(root))
    return game_dir


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("--title", required=True)
    parser.add_argument("--template", required=True)
    parser.add_argument("--theme")
    opts = parser.parse_args(argv)
    try:
        path = create(opts.id, opts.title, opts.template, opts.theme)
    except (ScaffoldError, manifest.ManifestError) as exc:
        print(f"newgame: {exc}", file=sys.stderr)
        return 1
    print(f"created {path.relative_to(ROOT)}; registry updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
