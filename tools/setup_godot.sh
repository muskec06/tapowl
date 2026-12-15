#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Download the pinned Godot editor (and optionally export templates) into a cache
# directory outside the repo. Idempotent and quiet; prints the binary path.
#
# Usage: tools/setup_godot.sh [--web] [--android] [--slim] [--templates]
#   --web        only the web export template (~10 MB, by range request)
#   --android    only the Android APK templates (~225 MB, by range request)
#   --templates  the full export template archive (1.3 GB)
#   --slim       the slim release templates (tools/slim, D-037) into <cache>/slim/<tag>/
# Cache: $TAPOWL_CACHE (default ~/.cache/tapowl)/godot/<version>/
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PIN="$ROOT/tools/godot-version.json"
WITH_TEMPLATES=0
WITH_WEB=0
WITH_ANDROID=0
WITH_SLIM=0
for arg in "$@"; do
  case "$arg" in
    --templates) WITH_TEMPLATES=1 ;;
    --web) WITH_WEB=1 ;;
    --android) WITH_ANDROID=1 ;;
    --slim) WITH_SLIM=1 ;;
    *) echo "unknown argument: $arg" >&2; exit 2 ;;
  esac
done

# pin <dotted.key>: read a value from the pin file.
pin() {
  python3 -c 'import json,sys
d = json.load(open(sys.argv[1]))
for k in sys.argv[2].split("."):
    d = d[k]
print(d)' "$PIN" "$1"
}

VERSION="$(pin version)"
BASE_URL="$(pin base_url)"
CACHE="${TAPOWL_CACHE:-$HOME/.cache/tapowl}/godot/$VERSION"
mkdir -p "$CACHE"

# fetch <archive> <sha512>: download into the cache once and verify the checksum.
fetch() {
  local name="$1" sum="$2" dest="$CACHE/$1"
  if [ -f "$dest" ] && echo "$sum  $dest" | sha512sum -c --status; then
    return 0
  fi
  curl -fsSL --retry 4 --retry-delay 2 -o "$dest.part" "$BASE_URL/$name"
  if ! echo "$sum  $dest.part" | sha512sum -c --status; then
    rm -f "$dest.part"
    echo "checksum mismatch for $name" >&2
    exit 1
  fi
  mv "$dest.part" "$dest"
}

BIN_NAME="$(pin editor.binary)"
BIN="$CACHE/$BIN_NAME"
if [ ! -x "$BIN" ]; then
  ARCHIVE="$(pin editor.archive)"
  fetch "$ARCHIVE" "$(pin editor.sha512)"
  python3 -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extract(sys.argv[2], sys.argv[3])" \
    "$CACHE/$ARCHIVE" "$BIN_NAME" "$CACHE"
  chmod +x "$BIN"
  rm -f "$CACHE/$ARCHIVE"
fi

# Godot looks for templates in ~/.local/share/godot/export_templates/<x.y.stable>/
TPL_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/godot/export_templates/${VERSION/-/.}"

# range_fetch <pin section>: take the section's files out of the template archive.
range_fetch() {
  local tpz_url="$BASE_URL/$(pin export_templates.archive)"
  python3 -c 'import json,sys
for name, sum in json.load(open(sys.argv[1]))[sys.argv[2]]["files"].items():
    print(name, sum)' "$PIN" "$1" | while read -r name sum; do
    if [ -f "$TPL_DIR/$name" ] && echo "$sum  $TPL_DIR/$name" | sha512sum -c --status; then
      continue
    fi
    python3 "$ROOT/tools/remote_zip.py" "$tpz_url" "templates/$name" "$TPL_DIR/$name" "$sum" >/dev/null
  done
}

if [ "$WITH_WEB" = 1 ]; then
  range_fetch web_templates
fi

if [ "$WITH_ANDROID" = 1 ]; then
  range_fetch android_templates
fi

# Slim templates are kept apart from the stock ones; exports name them as custom templates.
if [ "$WITH_SLIM" = 1 ]; then
  SLIM_TAG="$(pin slim_templates.tag)"
  SLIM_URL="$(pin slim_templates.base_url)"
  SLIM_DIR="$CACHE/slim/$SLIM_TAG"
  mkdir -p "$SLIM_DIR"
  python3 -c 'import json,sys
for name, sum in json.load(open(sys.argv[1]))["slim_templates"]["files"].items():
    print(name, sum)' "$PIN" | while read -r name sum; do
    dest="$SLIM_DIR/$name"
    if [ -f "$dest" ] && echo "$sum  $dest" | sha512sum -c --status; then
      continue
    fi
    curl -fsSL --retry 4 --retry-delay 2 -o "$dest.part" "$SLIM_URL/$name"
    if ! echo "$sum  $dest.part" | sha512sum -c --status; then
      rm -f "$dest.part"
      echo "checksum mismatch for slim $name" >&2
      exit 1
    fi
    mv "$dest.part" "$dest"
  done
fi

if [ "$WITH_TEMPLATES" = 1 ]; then
  if [ ! -f "$TPL_DIR/version.txt" ]; then
    TPL="$(pin export_templates.archive)"
    fetch "$TPL" "$(pin export_templates.sha512)"
    mkdir -p "$TPL_DIR"
    python3 - "$CACHE/$TPL" "$TPL_DIR" <<'PY'
import sys, zipfile
from pathlib import Path
src, dest = sys.argv[1], Path(sys.argv[2])
with zipfile.ZipFile(src) as z:
    for info in z.infolist():
        name = info.filename.split("/", 1)[-1]  # strip leading "templates/"
        if not name or info.is_dir():
            continue
        (dest / name).write_bytes(z.read(info))
PY
    rm -f "$CACHE/$TPL"
  fi
fi

echo "$BIN"
