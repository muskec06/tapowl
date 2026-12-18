# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pinned Godot Android plugins (tools/plugins.json): check the pins, fetch and verify.

Binaries go to $TAPOWL_CACHE/plugins/<name>/<version>/ and are checked by sha512;
nothing is committed (D-014, D-015).

Usage: python3 tools/plugins.py check             offline: pins well formed, licenses allowed
       python3 tools/plugins.py fetch [NAME ...]  download missing files, verify all
       python3 tools/plugins.py plan NAME         list archive entries -> project paths
       python3 tools/plugins.py install DIR       install all plugins into a project copy

install() is for the temporary export copy only (tools/export_android.py), never for
games/<id>/project. It also writes the marker files that stop the AdMob editor plugin
from downloading binaries by itself in headless mode, and enables the editor plugins.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / "tools" / "plugins.json"
# Permissive licenses that can ship inside an AGPL-3.0 game (D-007).
ALLOWED_LICENSES = {"MIT", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0", "Zlib"}
URL_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/releases/download/[\w.-]+/[\w.-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{128}$")


class PluginError(Exception):
    pass


def load(path=PINS):
    return json.loads(Path(path).read_text())


def cache_dir():
    return Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl")) / "plugins"


def problems(pins):
    """Return a list of problems in a plugins.json document (empty when fine)."""
    out = []
    plugins = pins.get("plugins")
    if not isinstance(plugins, dict) or not plugins:
        return ["no plugins"]
    for name, p in plugins.items():
        for key in ("name", "version", "license", "source", "files"):
            if not p.get(key):
                out.append(f"{name}: missing {key}")
        if p.get("license") and p["license"] not in ALLOWED_LICENSES:
            out.append(f"{name}: license {p['license']} not allowed")
        for fname, f in (p.get("files") or {}).items():
            where = f"{name}/{fname}"
            if not URL_RE.match(f.get("url", "")):
                out.append(f"{where}: url is not a pinned GitHub release download")
            elif not f["url"].endswith("/" + fname):
                out.append(f"{where}: url does not end with the file name")
            if not SHA_RE.match(f.get("sha512", "")):
                out.append(f"{where}: sha512 missing or malformed")
            if not isinstance(f.get("size"), int) or f["size"] <= 0:
                out.append(f"{where}: size missing")
            rule = f.get("install")
            if not isinstance(rule, dict) or "from" not in rule or "to" not in rule:
                out.append(f"{where}: install rule needs from and to")
            elif not rule["to"].startswith("addons/") or ".." in rule["to"]:
                out.append(f"{where}: install target must be under addons/")
    return out


def file_path(name, fname, pins=None):
    pins = pins or load()
    return cache_dir() / name / pins["plugins"][name]["version"] / fname


def sha512(path):
    h = hashlib.sha512()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(names=None, pins=None, log=print):
    """Download missing files and verify every file of the named plugins; return paths."""
    pins = pins or load()
    names = names or list(pins["plugins"])
    paths = []
    for name in names:
        if name not in pins["plugins"]:
            raise PluginError(f"unknown plugin {name}")
        for fname, f in pins["plugins"][name]["files"].items():
            dest = file_path(name, fname, pins)
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    with urllib.request.urlopen(f["url"], timeout=120) as resp:
                        shutil.copyfileobj(resp, tmp)
                Path(tmp.name).replace(dest)
                log(f"downloaded {name}/{fname}")
            if sha512(dest) != f["sha512"]:
                dest.unlink()
                raise PluginError(f"{name}/{fname}: sha512 mismatch (file removed)")
            paths.append(dest)
    log(f"plugins verified: {len(paths)} files")
    return paths


def plan_entries(entries, rule):
    """Map archive entry names to project paths by an install rule; directories and
    skipped or unlisted entries are left out. Entries that escape the target fail."""
    src, dst = rule["from"], rule["to"]
    skip, only = rule.get("skip", []), rule.get("only")
    out = {}
    for entry in entries:
        if entry.endswith("/") or not entry.startswith(src):
            continue
        rel = entry[len(src):]
        if any(rel.startswith(s) for s in skip):
            continue
        if only is not None and not any(rel == o or (o.endswith("/") and rel.startswith(o))
                                        for o in only):
            continue
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise PluginError(f"unsafe archive entry {entry}")
        out[entry] = dst + rel
    return out


def plan(name, pins=None):
    """Archive entry -> project path for every file of a fetched plugin."""
    pins = pins or load()
    result = {}
    for fname, f in pins["plugins"][name]["files"].items():
        with zipfile.ZipFile(file_path(name, fname, pins)) as z:
            for entry, target in plan_entries(z.namelist(), f["install"]).items():
                result[f"{fname}:{entry}"] = target
    return result


# Files written next to the archives: the AdMob editor plugin downloads missing iOS
# binaries in headless mode unless a package marker exists, and hides its C# folder by
# writing a .gdignore into it.
MARKERS = {
    "admob": {
        "addons/admob/ios/bin/package.gd":
            "# Marker written by tools/plugins.py: no iOS binaries in Android builds.\n"
            'const VERSION := "{version}"\n',
        "addons/admob/csharp/.gdignore": "",
    },
}
EDITOR_PLUGINS = {
    "admob": "res://addons/admob/plugin.cfg",
    "billing": "res://addons/GodotGooglePlayBilling/plugin.cfg",
}


def enable_editor_plugins(project_godot, paths):
    """Add plugin.cfg paths to [editor_plugins] enabled= in project.godot text."""
    text = Path(project_godot).read_text(encoding="utf-8")
    found = re.search(r'(?m)^\[editor_plugins\]\s*\nenabled=PackedStringArray\((.*)\)$', text)
    current = re.findall(r'"([^"]+)"', found.group(1)) if found else []
    wanted = current + [p for p in paths if p not in current]
    line = "enabled=PackedStringArray(" + ", ".join(f'"{p}"' for p in wanted) + ")"
    if found:
        text = text[:found.start()] + "[editor_plugins]\n\n" + line + text[found.end():]
    else:
        text = text.rstrip("\n") + "\n\n[editor_plugins]\n\n" + line + "\n"
    Path(project_godot).write_text(text, encoding="utf-8")


def install(project, names=None, pins=None, log=print):
    """Fetch, verify and unpack the plugins into a project copy; return installed names."""
    pins = pins or load()
    names = names or list(pins["plugins"])
    project = Path(project)
    fetch(names, pins, log=lambda _: None)
    count = 0
    for name in names:
        for fname, f in pins["plugins"][name]["files"].items():
            with zipfile.ZipFile(file_path(name, fname, pins)) as z:
                for entry, target in plan_entries(z.namelist(), f["install"]).items():
                    dest = project / target
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(z.read(entry))
                    count += 1
        for rel, text in MARKERS.get(name, {}).items():
            dest = project / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text.replace("{version}", pins["plugins"][name]["version"]))
    enable_editor_plugins(project / "project.godot", [EDITOR_PLUGINS[n] for n in names])
    log(f"plugins installed: {', '.join(names)} ({count} files)")
    return names


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    f = sub.add_parser("fetch")
    f.add_argument("names", nargs="*")
    pl = sub.add_parser("plan")
    pl.add_argument("name")
    ins = sub.add_parser("install")
    ins.add_argument("project")
    args = ap.parse_args(argv)
    pins = load()
    try:
        if args.cmd == "check":
            bad = problems(pins)
            for line in bad:
                print(f"FAIL {line}")
            if not bad:
                names = [n + " " + p["version"] for n, p in pins["plugins"].items()]
                print("plugins OK: " + ", ".join(names))
            return 1 if bad else 0
        if args.cmd == "fetch":
            fetch(args.names, pins)
            return 0
        if args.cmd == "install":
            install(args.project, pins=pins)
            return 0
        for entry, target in sorted(plan(args.name, pins).items()):
            print(f"{entry} -> {target}")
        return 0
    except (PluginError, OSError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
