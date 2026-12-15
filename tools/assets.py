# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check a game's asset manifest (games/<id>/assets.json, D-009).

Usage: python3 tools/assets.py <id> [--fix-checksums]
       python3 tools/assets.py --all
Every entry needs a path (a file under the game folder, or "synth:<preset>" for a sound
the kit makes in code), a kind, a source text, a license from LICENSES and, for files,
the sha256 of the file. Asset files under project/ (by extension, outside addons/ and
.godot/) that are not listed fail, and so do listed files that are gone.
Images: SVGs pass the authored-svg check (self-contained, viewBox, <= 64 KB); rasters are
at most MAX_RASTER_BYTES and MAX_RASTER_SIDE px; Godot import settings stay lossless
without mipmaps; SVG colors come from design/style.json, whose contrast pairs hold
(tools/style.py; the style sheet is required from stage polish). Sounds (sfx, music) must be OGG files that pass tools/audio.py check (needs ffprobe;
TAPOWL_REQUIRE_FFMPEG=1 makes its absence an error).
--fix-checksums writes missing or stale checksums (after a deliberate change of a file).
"""

import argparse
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path

import audio
import manifest
import style
from providers import authored_svg

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = 1
KINDS = {
    "image": (".svg", ".png", ".webp", ".jpg", ".jpeg"),
    "sfx": (".ogg",),  # WAV and others go through tools/audio.py convert
    "music": (".ogg",),
    "font": (".ttf", ".otf", ".woff2"),
}
EXTENSIONS = sorted({ext for exts in KINDS.values() for ext in exts} | {".mp3", ".wav", ".woff"})
# Licenses whose terms allow shipping inside an AGPL-3.0-or-later game (D-007).
LICENSES = ("AGPL-3.0-or-later", "CC0-1.0", "CC-BY-4.0", "OFL-1.1", "MIT", "Apache-2.0",
            "BSD-2-Clause", "BSD-3-Clause", "Zlib")
SKIP_DIRS = ("addons", ".godot")  # the kit tracks its own files; .godot is the import cache
MAX_RASTER_BYTES = 512 * 1024
MAX_RASTER_SIDE = 2048
SYNTH = re.compile(r"^synth:[a-z][a-z0-9_]*$")
FIELDS = ("path", "kind", "source", "license", "sha256")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def asset_files(game_dir):
    """Asset files under project/ (relative to the game folder), sorted."""
    game_dir = Path(game_dir)
    project = game_dir / "project"
    out = []
    for path in project.rglob("*"):
        rel = path.relative_to(project)
        if path.is_file() and path.suffix.lower() in EXTENSIONS and rel.parts[0] not in SKIP_DIRS:
            out.append(path.relative_to(game_dir).as_posix())
    return sorted(out)


def load(game_dir):
    return json.loads((Path(game_dir) / "assets.json").read_text())


def check(game_dir):
    """Problems of the game's assets.json, as short texts (empty when it is fine)."""
    game_dir = Path(game_dir)
    try:
        data = load(game_dir)
    except (OSError, ValueError) as exc:
        return [f"assets.json unreadable: {exc}"]
    if data.get("schema") != SCHEMA or not isinstance(data.get("assets"), list):
        return [f"assets.json needs schema {SCHEMA} and an assets list"]
    problems, seen = [], set()
    for i, entry in enumerate(data["assets"]):
        if not isinstance(entry, dict):
            problems.append(f"assets[{i}] is not an object")
            continue
        path = str(entry.get("path", ""))
        where = path or f"assets[{i}]"
        unknown = sorted(set(entry) - set(FIELDS))
        if unknown:
            problems.append(f"{where}: unknown field {', '.join(unknown)}")
        if path in seen:
            problems.append(f"{where}: listed twice")
        seen.add(path)
        kind = entry.get("kind")
        if kind not in KINDS:
            problems.append(f"{where}: kind must be one of {', '.join(KINDS)}")
        if not str(entry.get("source", "")).strip():
            problems.append(f"{where}: source missing")
        if entry.get("license") not in LICENSES:
            problems.append(f"{where}: license {entry.get('license')!r} not in the allowlist")
        if path.startswith("synth:"):
            if not SYNTH.match(path) or kind != "sfx":
                problems.append(f"{where}: synth entries are sfx named synth:<preset>")
            continue
        if not path.startswith("project/") or ".." in Path(path).parts:
            problems.append(f"{where}: path must be under project/")
            continue
        file = game_dir / path
        if not file.is_file():
            problems.append(f"{where}: file missing")
            continue
        if kind in KINDS and file.suffix.lower() not in KINDS[kind]:
            problems.append(f"{where}: {file.suffix} is not a {kind} file")
        if entry.get("sha256") != sha256(file):
            problems.append(f"{where}: sha256 missing or stale (assets.py --fix-checksums)")
        if kind == "image":
            problems += [f"{where}: {p}" for p in image_problems(file)]
        if kind in ("sfx", "music") and file.suffix.lower() == ".ogg":
            if audio.tools_ready():
                problems += [f"{where}: {p}" for p in audio.check(file, kind)]
            elif os.environ.get("TAPOWL_REQUIRE_FFMPEG") == "1":
                problems.append(f"{where}: ffprobe missing, audio not checked")
    for path in asset_files(game_dir):
        if path not in seen:
            problems.append(f"{path}: not listed in assets.json")
    svgs = [game_dir / e["path"] for e in data["assets"] if isinstance(e, dict)
            and str(e.get("path", "")).endswith(".svg") and (game_dir / e["path"]).is_file()]
    problems += style.check(game_dir, required=_from_polish(game_dir), svgs=svgs)
    return problems


def _from_polish(game_dir):
    """True when the game's stage is polish or later (the style sheet is required)."""
    try:
        stage = json.loads((Path(game_dir) / "game.json").read_text()).get("stage")
        return manifest.STAGES.index(stage) >= manifest.STAGES.index("polish")
    except (OSError, ValueError):
        return False


def image_size(path):
    """(width, height) of a PNG, WebP or JPEG file from its header, or None."""
    data = Path(path).read_bytes()[:64 * 1024]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        chunk = data[12:16]
        if chunk == b"VP8X":
            return (int.from_bytes(data[24:27], "little") + 1,
                    int.from_bytes(data[27:30], "little") + 1)
        if chunk == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data) and data[i] == 0xFF:
            marker, length = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + length
    return None


def import_problems(path):
    """Import settings that make a texture lossy or add mipmaps (the .import file, when
    Godot has written one)."""
    imp = Path(str(path) + ".import")
    if not imp.exists():
        return []
    params = dict(re.findall(r"^([\w/]+)=(.*)$", imp.read_text(), re.M))
    out = []
    if params.get("compress/mode", "0") != "0":
        out.append("import compress/mode must be 0 (lossless)")
    if params.get("mipmaps/generate", "false") != "false":
        out.append("import mipmaps/generate must be false (2D UI art)")
    return out


def image_problems(path):
    """Art rules of the assets gate (D-043)."""
    path = Path(path)
    out = import_problems(path)
    if path.suffix.lower() == ".svg":
        return authored_svg.check_svg(path.read_text(encoding="utf-8", errors="replace")) + out
    if path.stat().st_size > MAX_RASTER_BYTES:
        out.append(f"{path.stat().st_size // 1024} KB > {MAX_RASTER_BYTES // 1024} KB")
    dims = image_size(path)
    if dims is None:
        out.append("unreadable image header")
    elif max(dims) > MAX_RASTER_SIDE:
        out.append(f"{dims[0]}x{dims[1]} px > {MAX_RASTER_SIDE} px")
    return out


def fix_checksums(game_dir):
    """Write the sha256 of every listed file that exists; return the paths changed."""
    game_dir = Path(game_dir)
    data = load(game_dir)
    changed = []
    for entry in data["assets"]:
        file = game_dir / str(entry.get("path", ""))
        if str(entry.get("path", "")).startswith("project/") and file.is_file():
            digest = sha256(file)
            if entry.get("sha256") != digest:
                entry["sha256"] = digest
                changed.append(entry["path"])
    if changed:
        (game_dir / "assets.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return changed


def gate(game_dir):
    """(ok, reason) for verify.py."""
    problems = check(game_dir)
    if problems:
        more = f" (+{len(problems) - 3} more)" if len(problems) > 3 else ""
        return False, "; ".join(problems[:3]) + more
    entries = load(game_dir)["assets"]
    files = sum(1 for e in entries if not e["path"].startswith("synth:"))
    return True, f"{len(entries)} assets ({files} files), licenses ok"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--fix-checksums", action="store_true")
    args = parser.parse_args(argv)
    if bool(args.id) == args.all:
        parser.error("give a game id or --all")
    ids = sorted(p.name for p in (ROOT / "games").iterdir()
                 if (p / "assets.json").exists()) if args.all else [args.id]
    failed = False
    for game_id in ids:
        game_dir = ROOT / "games" / game_id
        if args.fix_checksums:
            for path in fix_checksums(game_dir):
                print(f"{game_id}: checksum written for {path}")
        ok, reason = gate(game_dir)
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'} assets {game_id} {reason}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
