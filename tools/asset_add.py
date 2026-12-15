# SPDX-License-Identifier: AGPL-3.0-or-later
"""Add an asset to a game through a provider and record it in assets.json.

Usage: python3 tools/asset_add.py <id> <provider> <request> [--name NAME] [--replace]
       python3 tools/asset_add.py --list
<provider>: authored-svg (request: an SVG file), synth (request: a kit synth preset),
fake (tests; needs TAPOWL_FAKE_PROVIDER_KEY). The file goes to project/art/<name>.svg
(images) or project/audio/<name>.ogg (sounds, converted and checked by tools/audio.py);
NAME defaults to the request's stem.
The entry gets the provider's source and license and the file's sha256; the assets gate
must pass afterwards. --replace overwrites an asset that is already listed.
"""

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

import assets
import audio
import providers
import style

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {"image": "art", "sfx": "audio", "music": "audio", "font": "fonts"}
NAME = re.compile(r"^[a-z][a-z0-9_]{0,39}$")


class AddError(Exception):
    pass


def add(game_id, provider_name, request, name=None, replace=False, root=ROOT):
    """Make the asset and record it; return the assets.json entry."""
    game_dir = Path(root) / "games" / game_id
    if not (game_dir / "assets.json").exists():
        raise AddError(f"no game {game_id} (games/{game_id}/assets.json)")
    provider = providers.get(provider_name)
    ok, why = provider.available()
    if not ok:
        raise AddError(f"provider {provider.name} not available: {why}")
    name = name or Path(request).stem
    if not NAME.match(name):
        raise AddError(f"asset name {name!r}: lowercase letters, digits and _")
    kind = provider.kinds[0]
    sound = kind in ("sfx", "music")
    rel = f"project/{FOLDERS[kind]}/{name}{'.ogg' if sound else provider.extension}"
    data = assets.load(game_dir)
    listed = [e for e in data["assets"] if e.get("path") == rel]
    if listed and not replace:
        raise AddError(f"{rel} is already listed (use --replace)")
    out = game_dir / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    if sound:  # every sound ships as checked OGG (tools/audio.py)
        with tempfile.TemporaryDirectory() as tmp:
            result = provider.make(request, Path(tmp) / f"raw{provider.extension}")
            try:
                audio.convert(result.path, out, kind)
            except audio.AudioError as exc:
                raise AddError(str(exc)) from None
    else:
        result = provider.make(request, out)
        if out.suffix == ".svg":
            off = style.off_palette(game_dir, out)
            if off:
                out.unlink()
                raise AddError(f"{rel}: " + "; ".join(off))
    entry = {"path": rel, "kind": result.kind, "source": result.source,
             "license": result.license, "sha256": assets.sha256(out)}
    data["assets"] = [e for e in data["assets"] if e.get("path") != rel] + [entry]
    (game_dir / "assets.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    problems = [p for p in assets.check(game_dir) if p.startswith(rel)]
    if problems:
        raise AddError("; ".join(problems))
    return entry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("provider", nargs="?")
    parser.add_argument("request", nargs="?")
    parser.add_argument("--name")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--list", action="store_true", help="providers and whether they can run")
    args = parser.parse_args(argv)
    if args.list:
        for p in providers.registry().values():
            ok, why = p.available()
            print(f"{p.name}: {', '.join(p.kinds)} -> {p.extension}; "
                  f"{'available' if ok else 'not available: ' + why}")
        return 0
    if not (args.id and args.provider and args.request):
        parser.error("give <id> <provider> <request>, or --list")
    try:
        entry = add(args.id, args.provider, args.request, args.name, args.replace)
    except (AddError, providers.ProviderError, OSError) as exc:
        print(f"asset_add: {exc}", file=sys.stderr)
        return 1
    print(f"{args.id}: added {entry['path']} ({entry['kind']}, {entry['license']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
