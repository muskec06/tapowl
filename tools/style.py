# SPDX-License-Identifier: AGPL-3.0-or-later
"""Game style sheet (games/<id>/design/style.json): palette and contrast checks.

Usage: python3 tools/style.py <id>
The style sheet names the game's own art colors and the contrast pairs that must hold:
  {"schema": 1, "colors": {"ink": "#14202f", ...}, "stroke": [..], "radius": n,
   "notes": "...", "contrast": [{"fg": "ink", "bg": "items", "min": 3.0, "why": "..."}]}
Allowed SVG colors are the style colors plus the game's UI palette (project/ui/palette.json,
else the kit one) and item colors (project/ui/items.json). In contrast pairs a color is a
style color name, a UI palette role, "items" (every item color), "hidden" or "#rrggbb".
The assets gate runs these checks; from stage polish the style sheet is required (D-044).
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = 1
KIT_PALETTE = ROOT / "kit" / "ui" / "palette.json"
HEX = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
FUNCTION_COLOR = re.compile(r"\b(?:rgba?|hsla?)\(", re.IGNORECASE)
FIELDS = ("schema", "colors", "stroke", "radius", "notes", "contrast")


def normalize(color):
    """'#ABC' or '#aabbcc' -> 'aabbcc'."""
    c = color.strip().lstrip("#").lower()
    return "".join(ch * 2 for ch in c) if len(c) == 3 else c


def luminance(color):
    """WCAG relative luminance of an 'rrggbb' color."""
    channels = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(fg, bg):
    hi, lo = sorted((luminance(normalize(fg)), luminance(normalize(bg))), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def load(game_dir):
    """The style sheet dict, or None when the game has none."""
    path = Path(game_dir) / "design" / "style.json"
    return _json(path, {"schema": "unreadable"}) if path.exists() else None


def ui_palette(game_dir):
    own = Path(game_dir) / "project" / "ui" / "palette.json"
    return {k: v for k, v in _json(own if own.exists() else KIT_PALETTE, {}).items()
            if isinstance(v, str) and HEX.fullmatch(v)}


def items(game_dir):
    data = _json(Path(game_dir) / "project" / "ui" / "items.json", {})
    return [c for c in data.get("colors", []) if isinstance(c, str)], data.get("hidden")


def resolve(game_dir, name, style):
    """Colors ('rrggbb') a contrast-pair name stands for; [] when unknown."""
    if name == "items":
        return [normalize(c) for c in items(game_dir)[0]]
    if name == "hidden":
        hidden = items(game_dir)[1]
        return [normalize(hidden)] if hidden else []
    if isinstance(name, str) and HEX.fullmatch(name):
        return [normalize(name)]
    for table in (style.get("colors", {}), ui_palette(game_dir)):
        if name in table:
            return [normalize(table[name])]
    return []


def allowed(game_dir, style):
    colors = list(style.get("colors", {}).values()) + list(ui_palette(game_dir).values())
    item_colors, hidden = items(game_dir)
    colors += item_colors + ([hidden] if hidden else [])
    return {normalize(c) for c in colors if isinstance(c, str) and HEX.fullmatch(c)}


def svg_colors(text):
    """(hex colors 'rrggbb', uses rgb()/hsl() colors) of an SVG text."""
    return {normalize(c) for c in HEX.findall(text)}, bool(FUNCTION_COLOR.search(text))


def off_palette(game_dir, path, style=None):
    """Problems of one SVG against the style palette (empty when it is fine)."""
    style = style if style is not None else load(game_dir)
    if not style:
        return []
    found, functions = svg_colors(Path(path).read_text(encoding="utf-8", errors="replace"))
    out = []
    extra = sorted(found - allowed(game_dir, style))
    if extra:
        out.append("colors not in design/style.json: " + ", ".join("#" + c for c in extra))
    if functions:
        out.append("rgb()/hsl() colors: write them as #rrggbb from the style palette")
    return out


def check(game_dir, required=False, svgs=()):
    """Problems of the style sheet, the listed SVGs and the contrast pairs."""
    game_dir = Path(game_dir)
    style = load(game_dir)
    if style is None:
        return ["design/style.json missing (required from stage polish)"] if required else []
    if style.get("schema") != SCHEMA or not isinstance(style.get("colors"), dict):
        return [f"design/style.json needs schema {SCHEMA} and a colors object"]
    problems = [f"design/style.json: unknown field {k}" for k in style if k not in FIELDS]
    for name, value in style["colors"].items():
        if not (isinstance(value, str) and HEX.fullmatch(value)):
            problems.append(f"design/style.json: color {name} is not #rrggbb")
    for svg in svgs:
        problems += [f"{Path(svg).relative_to(game_dir).as_posix()}: {p}"
                     for p in off_palette(game_dir, svg, style)]
    for pair in style.get("contrast", []):
        fgs, bgs = resolve(game_dir, pair.get("fg"), style), resolve(game_dir, pair.get("bg"), style)
        minimum = float(pair.get("min", 3.0))
        if not fgs or not bgs:
            problems.append(f"contrast {pair.get('fg')} on {pair.get('bg')}: unknown color name")
            continue
        for fg in fgs:
            for bg in bgs:
                ratio = contrast(fg, bg)
                if ratio < minimum:
                    problems.append(f"contrast #{fg} on #{bg} is {ratio:.2f} < {minimum} "
                                    f"({pair.get('fg')} on {pair.get('bg')})")
    return problems


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(__doc__.splitlines()[2], file=sys.stderr)
        return 2
    game_dir = ROOT / "games" / args[0]
    svgs = sorted((game_dir / "project").rglob("*.svg"))
    svgs = [p for p in svgs if "addons" not in p.relative_to(game_dir / "project").parts]
    problems = check(game_dir, required=True, svgs=svgs)
    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'PASS'} style {args[0]} ({len(svgs)} SVGs)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
