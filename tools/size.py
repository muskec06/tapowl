# SPDX-License-Identifier: AGPL-3.0-or-later
"""Measure export sizes: web (wasm, pck, gzip download), APK and AAB (per-ABI download).

Usage: python3 tools/size.py <id> [--web DIR] [--android FILE ...] [--record] [--markdown]
       python3 tools/size.py --all [--web-site DIR] [--android FILE ...] [--markdown]
--web DIR: a web export of the game (default: export now; needs the web template).
--web-site DIR: a site built by export_web.py --site (DIR/<id>/ per game).
--android FILE: sizes.json written by export_android.py --out (APK and/or AAB runs).
--record: write the numbers to games/<id>/game.json "size" (CI cannot push, so sessions
record them from the job artifacts; D-036).
--markdown: print a table for $GITHUB_STEP_SUMMARY instead of the plain report.
Budgets (BUDGETS): warnings in the size gate before stage verified, failures from it (D-038).
"""

import argparse
import datetime
import gzip
import json
import struct
import sys
import zipfile
from pathlib import Path

import manifest

ROOT = Path(__file__).resolve().parent.parent
MB = 1024 * 1024
# Download budgets (bytes) from the phase-3/04 baseline and the slim template target;
# android_download raised to 25 MB for store builds with ad and billing plugins (D-055).
BUDGETS = {"web_download": 8 * MB, "android_download": 25 * MB}
WEB_FILES = ("index.wasm", "index.pck", "index.js", "index.html")


class SizeError(Exception):
    pass


def pck_files(path):
    """[(name, bytes)] of a Godot 4 pack (format 3+ with a directory offset), largest first."""
    data = Path(path).read_bytes()
    if data[:4] != b"GDPC":
        raise SizeError(f"{path} is not a Godot pack")
    version = struct.unpack("<I", data[4:8])[0]
    if version < 3:
        raise SizeError(f"pack format {version} not supported (need 3+)")
    pos = struct.unpack("<Q", data[32:40])[0]  # directory offset
    count = struct.unpack("<I", data[pos:pos + 4])[0]
    pos += 4
    files = []
    for _ in range(count):
        length = struct.unpack("<I", data[pos:pos + 4])[0]
        name = data[pos + 4:pos + 4 + length].rstrip(b"\0").decode()
        pos += 4 + length
        size = struct.unpack("<Q", data[pos + 8:pos + 16])[0]
        pos += 8 + 8 + 16 + 4  # offset, size, md5, flags
        files.append((name, size))
    return sorted(files, key=lambda f: -f[1])


def web_report(export_dir):
    """Sizes of a web export: raw and gzip (what a browser downloads from Pages)."""
    d = Path(export_dir)
    report = {"files": {}, "gzip": {}}
    for name in WEB_FILES:
        if (d / name).exists():
            raw = (d / name).read_bytes()
            report["files"][name] = len(raw)
            report["gzip"][name] = len(gzip.compress(raw, compresslevel=6))
    if "index.wasm" not in report["files"]:
        raise SizeError(f"no index.wasm in {d}")
    report["total"] = sum(report["files"].values())
    report["download"] = sum(report["gzip"].values())
    if (d / "index.pck").exists():
        report["pack_top"] = pck_files(d / "index.pck")[:8]
    return report


def apk_libs(apk):
    """{abi: engine library bytes (compressed in the APK)} from lib/<abi>/*.so."""
    libs = {}
    with zipfile.ZipFile(apk) as z:
        for info in z.infolist():
            parts = info.filename.split("/")
            if parts[0] == "lib" and len(parts) == 3 and parts[2].endswith(".so"):
                libs[parts[1]] = libs.get(parts[1], 0) + info.compress_size
    return libs


def android_report(sizes_files, game_id):
    """APK/AAB numbers of one game from export_android.py sizes.json files."""
    out = {}
    for path in sizes_files:
        for row in json.loads(Path(path).read_text()):
            if row["id"] != game_id:
                continue
            fmt = row.get("format", Path(row["apk"]).suffix[1:])
            if fmt == "aab":
                out["aab"] = row["bytes"]
                out["download"] = row.get("download", {})
            elif "x86_64" not in row["abis"] or len(row["abis"]) > 1:
                out["apk"] = row["bytes"]
                apk = Path(row["apk"])
                if not apk.exists():  # sizes.json from a downloaded artifact
                    apk = Path(path).parent / apk.name
                if apk.exists():
                    out["apk_libs"] = apk_libs(apk)
    return out


def audio_bytes(game_dir):
    """Bytes of the game's sound and music files (assets.json), counted in the budget."""
    game_dir = Path(game_dir)
    try:
        entries = json.loads((game_dir / "assets.json").read_text())["assets"]
    except (OSError, ValueError, KeyError):
        return 0
    return sum((game_dir / e["path"]).stat().st_size for e in entries
               if e.get("kind") in ("sfx", "music") and (game_dir / e["path"]).is_file())


def size_block(web=None, android=None, today=None, audio=None):
    """The game.json "size" block."""
    block = {"measured": (today or datetime.date.today()).isoformat()}
    if audio is not None:
        block["audio"] = audio
    if web:
        block["web_total"] = web["total"]
        block["web_download"] = web["download"]
    if android:
        for key in ("apk", "aab"):
            if key in android:
                block[key] = android[key]
        if android.get("download"):
            block["android_download"] = max(android["download"].values())
    return block


def budget_warnings(block):
    """Budget overruns of a size block, as short texts."""
    out = []
    for key, limit in BUDGETS.items():
        if key in block and block[key] > limit:
            out.append(f"{key.replace('_', ' ')} {block[key] / MB:.1f} MB > {limit / MB:.0f} MB")
    return out


def record(game_dir, block):
    path = Path(game_dir) / "game.json"
    data = json.loads(path.read_text())
    data["size"] = {**data.get("size", {}), **block}  # web and Android are measured apart
    errors = manifest.validate(data, str(path), Path(game_dir).name)
    if errors:
        raise SizeError("; ".join(errors))
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def markdown(rows):
    lines = ["| Game | Web download (gzip) | Web total | APK | AAB | Play download (max ABI) | Budget |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    f = lambda n: f"{n / MB:.1f} MB" if n else "–"
    for game_id, block in rows:
        warn = "; ".join(budget_warnings(block)) or "ok"
        lines.append(f"| {game_id} | {f(block.get('web_download'))} | {f(block.get('web_total'))} | "
                     f"{f(block.get('apk'))} | {f(block.get('aab'))} | "
                     f"{f(block.get('android_download'))} | {warn} |")
    return "\n".join(lines)


def plain(game_id, web, android, block):
    lines = [f"{game_id}:"]
    if web:
        lines.append(f"  web: {web['total'] / MB:.1f} MB, download {web['download'] / MB:.1f} MB "
                     f"(wasm {web['gzip']['index.wasm'] / MB:.1f} MB gzip)")
        for name, n in web.get("pack_top", [])[:5]:
            lines.append(f"    pack {n / 1024:7.1f} KB {name}")
    if android:
        for abi, n in android.get("apk_libs", {}).items():
            lines.append(f"  apk engine {abi}: {n / MB:.1f} MB")
        for abi, n in android.get("download", {}).items():
            lines.append(f"  play download {abi}: {n / MB:.1f} MB")
    if "audio" in block:
        lines.append(f"  audio files: {block['audio'] / 1024:.1f} KB (inside the web and Android sizes)")
    lines += [f"  budget: {w}" for w in budget_warnings(block)] or ["  budget: ok"]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--web")
    parser.add_argument("--web-site")
    parser.add_argument("--android", nargs="+", default=[])
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args(argv)
    if bool(args.id) == args.all:
        parser.error("give a game id or --all")
    if args.all:
        import registry
        first = manifest.STAGES.index("verified")
        ids = [g["id"] for g in registry.load_games(ROOT)
               if manifest.STAGES.index(g["stage"]) >= first]
    else:
        ids = [args.id]
    rows = []
    try:
        for game_id in ids:
            web = None
            if args.web_site and (Path(args.web_site) / game_id).is_dir():
                web = web_report(Path(args.web_site) / game_id)
            elif args.web:
                web = web_report(args.web)
            elif not args.all and not args.android:
                import export_web
                web = web_report(export_web.export(game_id)["out"])
            android = android_report(args.android, game_id) if args.android else None
            block = size_block(web, android, audio=audio_bytes(ROOT / "games" / game_id))
            rows.append((game_id, block))
            if args.record:
                record(ROOT / "games" / game_id, block)
            if not args.markdown:
                print(plain(game_id, web, android, block))
    except (SizeError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.markdown:
        print(markdown(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
