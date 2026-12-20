# SPDX-License-Identifier: AGPL-3.0-or-later
"""Store listing draft and screenshots for a game (verified stage).

Usage:
  python3 tools/store.py <id> init     copy the listing template if store/listing.json is missing
  python3 tools/store.py <id> shots    web export + scripted run → store/screenshots/*.jpg
  python3 tools/store.py <id> graphics Play icon (512) and feature graphic (1024x500) PNGs
                                       from project/icon.svg and store/feature.svg
  python3 tools/store.py <id> check    what the store gate checks
Listing limits follow the common store rules: title ≤ 30, short ≤ 80, full ≤ 4000
characters per locale. Screenshots are 1080x1920 (9:16) JPEGs of the scripted run.
Nothing here uploads anything; publishing is the user's decision.
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = Path(__file__).resolve().parent / "scaffold" / "store" / "listing.json"
LIMITS = {"title": 30, "short": 80, "full": 4000}
SHOT_PHONE = (360, 640)  # CSS px, 9:16
SHOT_SCALE = 3  # → 1080x1920
MIN_SHOTS, MAX_SHOTS = 4, 8
MIN_SIDE = 1080
MAX_RATIO = 2.0
JPEG_QUALITY = 85
# Play Console graphics for store candidates (phase-7/08a): rendered from hand-written SVG
# by `store.py <id> graphics`; graphics.json keeps each source's sha256 so a changed
# source without a new render fails the gate. (name: source, size, alpha allowed)
GRAPHICS = {"icon-512.png": ("project/icon.svg", (512, 512), True),
            "feature-1024x500.png": ("store/feature.svg", (1024, 500), False)}
MAX_ICON_BYTES = 1024 * 1024
PLACEHOLDER = "Placeholder app icon"
RENDER_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, out, w, h] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.goto('file://' + src);
  await p.screenshot({ path: out, omitBackground: true, clip: { x: 0, y: 0, width: +w, height: +h } });
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
"""


class StoreError(Exception):
    pass


def listing_problems(listing, locales):
    """Missing locales or fields, placeholders and texts over the limits."""
    problems = []
    texts = (listing or {}).get("locales") or {}
    for loc in locales:
        entry = texts.get(loc)
        if not isinstance(entry, dict):
            problems.append(f"listing misses locale {loc}")
            continue
        for field, limit in LIMITS.items():
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"{loc} {field} is empty")
            elif re.search(r"\bTODO\b|\{\{", value):
                problems.append(f"{loc} {field} still has a placeholder")
            elif len(value) > limit:
                problems.append(f"{loc} {field} has {len(value)} characters > {limit}")
    return problems


def jpeg_size(path):
    """(width, height) from a JPEG's SOF marker, without image libraries."""
    data = Path(path).read_bytes()
    if data[:2] != b"\xff\xd8":
        raise StoreError(f"{Path(path).name} is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise StoreError(f"{Path(path).name}: no size marker")


def screenshot_problems(folder):
    shots = sorted(Path(folder).glob("*.jpg"))
    if not MIN_SHOTS <= len(shots) <= MAX_SHOTS:
        return [f"{len(shots)} screenshots; need {MIN_SHOTS}..{MAX_SHOTS} (store.py shots)"]
    problems = []
    for path in shots:
        w, h = jpeg_size(path)
        if min(w, h) < MIN_SIDE or max(w, h) / min(w, h) > MAX_RATIO:
            problems.append(f"{path.name} is {w}x{h}; need ≥ {MIN_SIDE} px and ratio ≤ 2:1")
    return problems


def png_info(path):
    """(width, height, PNG color type) from the IHDR chunk."""
    head = Path(path).read_bytes()[:26]
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise StoreError(f"{Path(path).name} is not a PNG")
    w, h = struct.unpack(">II", head[16:24])
    return w, h, head[25]


def _sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def graphics(game_id, root=ROOT):
    """Render the Play icon and feature graphic from their SVG sources (needs node +
    Playwright); write store/graphics.json. Return {name: bytes}."""
    import subprocess
    import tempfile
    from PIL import Image
    game_dir = Path(root) / "games" / game_id
    record, sizes = {}, {}
    for name, (source, (w, h), alpha) in GRAPHICS.items():
        src = (game_dir / source).resolve()
        if not src.exists():
            raise StoreError(f"{source} missing")
        out = game_dir / "store" / name
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw.png"
            run = subprocess.run(["node", "-e", RENDER_JS, str(src), str(raw), str(w), str(h)],
                                 capture_output=True, text=True, timeout=120)
            if run.returncode != 0 or not raw.exists():
                raise StoreError(f"render {source} failed: {run.stderr.strip()[-300:]}")
            image = Image.open(raw).convert("RGBA" if alpha else "RGB")
            image.save(out, "PNG", optimize=True)
        record[name] = {"source": source, "sha256": _sha(src)}
        sizes[name] = out.stat().st_size
    (game_dir / "store" / "graphics.json").write_text(json.dumps(record, indent=2) + "\n")
    return sizes


def graphics_problems(game_dir):
    """Reasons the Play icon and feature graphic are missing, wrong or stale."""
    game_dir = Path(game_dir)
    icon = game_dir / "project" / "icon.svg"
    if icon.exists() and PLACEHOLDER in icon.read_text(encoding="utf-8"):
        return ["project/icon.svg is still the template placeholder"]
    path = game_dir / "store" / "graphics.json"
    if not path.exists():
        return ["store/graphics.json missing (store.py <id> graphics)"]
    record = json.loads(path.read_text())
    problems = []
    for name, (source, size, alpha) in GRAPHICS.items():
        png = game_dir / "store" / name
        if not png.exists():
            problems.append(f"store/{name} missing (store.py <id> graphics)")
            continue
        w, h, color = png_info(png)
        if (w, h) != size:
            problems.append(f"store/{name} is {w}x{h}; need {size[0]}x{size[1]}")
        if not alpha and color not in (0, 2):
            problems.append(f"store/{name} has alpha; Play needs no transparency")
        if name.startswith("icon") and png.stat().st_size > MAX_ICON_BYTES:
            problems.append(f"store/{name} is over 1 MB")
        src = game_dir / source
        if not src.exists() or record.get(name, {}).get("sha256") != _sha(src):
            problems.append(f"store/{name} is older than {source} (store.py <id> graphics)")
    return problems


def check(game_dir, locales, candidate=False):
    """Return (ok, reason) for the store gate; a store candidate also needs the Play
    icon and feature graphic."""
    game_dir = Path(game_dir)
    path = game_dir / "store" / "listing.json"
    if not path.exists():
        return False, "store/listing.json missing (store.py init)"
    try:
        listing = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False, "store/listing.json is not valid JSON"
    problems = listing_problems(listing, locales)
    try:
        problems += screenshot_problems(game_dir / "store" / "screenshots")
    except StoreError as exc:
        problems.append(str(exc))
    if candidate:
        try:
            problems += graphics_problems(game_dir)
        except StoreError as exc:
            problems.append(str(exc))
    if problems:
        return False, problems[0]
    count = len(list((game_dir / "store" / "screenshots").glob("*.jpg")))
    extra = "; icon and feature graphic" if candidate else ""
    return True, f"listing in {', '.join(locales)}; {count} screenshots{extra}"


def init(game_dir, title):
    path = Path(game_dir) / "store" / "listing.json"
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.read_text(encoding="utf-8").replace("{{TITLE}}", title),
                    encoding="utf-8")
    return True


def shots(game_id, root=ROOT):
    """Export, play the game's plan at 9:16 and save JPEG screenshots; return a report."""
    import export_web
    import web_play
    from PIL import Image  # only needed here; the gate itself reads JPEG headers
    game_dir = Path(root) / "games" / game_id
    plan = web_play.make_plan(game_id, root=root, phone=SHOT_PHONE)
    report = export_web.export(game_id, root=root)
    raw = game_dir / "build" / "logs" / "store"
    result = web_play.play(report["out"], plan, raw, scale=SHOT_SCALE, viewport=SHOT_PHONE)
    failed = web_play.problems(result, plan)
    if failed:
        raise StoreError(f"browser run failed: {failed[:2]}")
    out = game_dir / "store" / "screenshots"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for n, png in enumerate(result["shots"], 1):
        name = f"{n:02d}-{Path(png).stem}.jpg"
        Image.open(png).convert("RGB").save(out / name, "JPEG", quality=JPEG_QUALITY,
                                            optimize=True, progressive=True)
    total = sum(p.stat().st_size for p in out.glob("*.jpg"))
    return {"screenshots": len(result["shots"]), "screenshot_bytes": total,
            "web_bytes": report["bytes"], "wasm_bytes": report["wasm"],
            "pck_bytes": report["pck"]}


def main(argv=None):
    import manifest
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id")
    parser.add_argument("action", choices=("init", "shots", "graphics", "check"))
    args = parser.parse_args(argv)
    game_dir = ROOT / "games" / args.id
    try:
        data = manifest.load(game_dir / "game.json")
        if args.action == "init":
            print("created" if init(game_dir, data["title"]) else "exists",
                  game_dir / "store" / "listing.json")
            return 0
        if args.action == "shots":
            print(json.dumps(shots(args.id)))
        if args.action == "graphics":
            print(json.dumps(graphics(args.id)))
        candidate = bool(data.get("release", {}).get("android_plugins"))
        ok, reason = check(game_dir, data["locales"], candidate)
    except Exception as exc:  # reported, not raised
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"{'PASS' if ok else 'FAIL'} store {args.id} {reason}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
