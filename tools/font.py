# SPDX-License-Identifier: AGPL-3.0-or-later
"""The kit's bundled UI font: build the subset and check glyph coverage (D-045).

Usage: python3 tools/font.py build <source.ttf>   # needs fonttools == FONTTOOLS (dev only)
       python3 tools/font.py check [<id>]         # every .po text has a glyph in the font
The record kit/ui/fonts/fonts.json holds the family, license, source URL and sha256, the
weight instanced from the variable source, the kept unicode ranges, the tool version and
the sha256 of the shipped file. `build` reproduces the shipped file from the source.
`cmap()` reads a TrueType/OpenType cmap without dependencies, so the i18n gate can run
anywhere.
"""

import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "kit" / "ui" / "fonts"
RECORD = FONTS / "fonts.json"
FONTTOOLS = "4.55.3"
# Characters a translation may use without a glyph: whitespace and controls.
IGNORED = {"\n", "\t", "\r", " ", " "}


def load_record(path=RECORD):
    return json.loads(Path(path).read_text())


def font_path(record=None, folder=FONTS):
    record = record or load_record(folder / "fonts.json")
    return folder / record["file"]


def unicodes(ranges):
    """Code points of ["0020-007E", "011E", ...]."""
    out = set()
    for item in ranges:
        lo, _, hi = item.partition("-")
        out.update(range(int(lo, 16), int(hi or lo, 16) + 1))
    return out


def cmap(path):
    """Set of code points the font maps (cmap formats 4 and 12)."""
    data = Path(path).read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    offset = None
    for i in range(num_tables):
        tag, _, table_offset, _ = struct.unpack(">4sIII", data[12 + 16 * i:28 + 16 * i])
        if tag == b"cmap":
            offset = table_offset
    if offset is None:
        raise ValueError(f"{path}: no cmap table")
    count = struct.unpack(">H", data[offset + 2:offset + 4])[0]
    points = set()
    for i in range(count):
        _, _, sub = struct.unpack(">HHI", data[offset + 4 + 8 * i:offset + 12 + 8 * i])
        start = offset + sub
        fmt = struct.unpack(">H", data[start:start + 2])[0]
        if fmt == 4:
            segs = struct.unpack(">H", data[start + 6:start + 8])[0] // 2
            ends = struct.unpack(f">{segs}H", data[start + 14:start + 14 + 2 * segs])
            base = start + 16 + 2 * segs
            starts = struct.unpack(f">{segs}H", data[base:base + 2 * segs])
            for lo, hi in zip(starts, ends):
                if lo != 0xFFFF:
                    points.update(range(lo, hi + 1))
        elif fmt == 12:
            groups = struct.unpack(">I", data[start + 12:start + 16])[0]
            for g in range(groups):
                lo, hi, _ = struct.unpack(">III", data[start + 16 + 12 * g:start + 28 + 12 * g])
                points.update(range(lo, hi + 1))
    return points


def missing(texts, points):
    """Sorted characters of texts the font lacks."""
    return sorted({c for t in texts for c in t if c not in IGNORED and ord(c) not in points})


def po_texts(path):
    import verify  # local: verify imports this module
    return list(verify.read_po(Path(path)).values())


def check_project(project, locales, font=None):
    """{locale: [missing chars]} over the kit and game .po files of a Godot project."""
    project = Path(project)
    kit_font = project / "addons" / "tapowl_kit" / "ui" / "fonts"
    font = font or (font_path(folder=kit_font) if (kit_font / "fonts.json").exists() else None)
    if font is None:
        return {}
    points = cmap(font)
    out = {}
    for locale in locales:
        texts = []
        for po in (project / "addons" / "tapowl_kit" / "i18n" / f"{locale}.po",
                   project / "i18n" / f"{locale}.po"):
            if po.exists():
                texts += po_texts(po)
        gaps = missing(texts, points)
        if gaps:
            out[locale] = gaps
    return out


def build(source, record_path=RECORD):
    """Instance the variable source at the recorded weight, subset it and write the file."""
    import fontTools
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    if fontTools.version != FONTTOOLS:
        raise SystemExit(f"fonttools {FONTTOOLS} required (have {fontTools.version})")
    record = load_record(record_path)
    source_hash = hashlib.sha256(Path(source).read_bytes()).hexdigest()
    if source_hash != record["source_sha256"]:
        raise SystemExit(f"source sha256 {source_hash} differs from the record")
    font = TTFont(source)
    if "fvar" in font:
        font = instancer.instantiateVariableFont(font, {"wght": record["weight"]})
    options = subset.Options()
    options.layout_features = ["kern", "liga", "ccmp", "locl", "mark", "mkmk"]
    options.name_IDs = ["*"]
    options.notdef_outline = True
    options.drop_tables += ["STAT"]
    sub = subset.Subsetter(options)
    sub.populate(unicodes=unicodes(record["ranges"]))
    sub.subset(font)
    out = Path(record_path).parent / record["file"]
    font.recalcTimestamp = False  # keep the source time so builds are reproducible
    font.save(out)
    data = out.read_bytes()
    record["sha256"] = hashlib.sha256(data).hexdigest()
    Path(record_path).write_text(json.dumps(record, indent=2) + "\n")
    return out


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["build"] and len(args) == 2:
        print(build(args[1]))
        return 0
    if args[:1] == ["check"]:
        record = load_record()
        problems = 0
        points = cmap(font_path(record))
        for po in sorted((ROOT / "kit" / "i18n").glob("*.po")):
            gaps = missing(po_texts(po), points)
            problems += bool(gaps)
            print(f"kit {po.stem}: {'ok' if not gaps else 'missing ' + ''.join(gaps)}")
        for game in args[1:]:
            data = json.loads((ROOT / "games" / game / "game.json").read_text())
            gaps = check_project(ROOT / "games" / game / "project", data["locales"])
            problems += bool(gaps)
            print(f"{game}: {gaps or 'ok'}")
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
