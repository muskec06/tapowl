# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export games as Android APKs (non-gradle, debug-signed).

Usage: python3 tools/export_android.py <id> [--out DIR] [--abi ABI ...] [--release]
       python3 tools/export_android.py --all --out DIR [--abi ABI ...]
<id>: export one game to DIR/<id>.apk (default $TAPOWL_CACHE/android).
--all: every game at stage "verified" or later.
--abi: arm64-v8a, armeabi-v7a, x86_64 (emulator), x86; default arm64-v8a armeabi-v7a.
--release: release template, still signed with the debug key (no release key before
Phase 7, D-006).
Needs: tools/setup_godot.sh --android, an Android SDK in $ANDROID_HOME with the pinned
build-tools, and Java ($JAVA_HOME or java on PATH). The project is copied to a temporary
folder with a generated Android preset, so the game folder is never changed.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import godot
import manifest
import registry

ROOT = Path(__file__).resolve().parent.parent
ABIS = ("arm64-v8a", "armeabi-v7a", "x86_64", "x86")
DEFAULT_ABIS = ("arm64-v8a", "armeabi-v7a")
KEY_ALIAS = "androiddebugkey"
KEY_PASS = "android"  # the public, well-known Android debug key password


class ExportError(Exception):
    pass


def cache_dir():
    return Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl"))


def template_path(release=False):
    version = godot.pinned()["version"].replace("-", ".")
    data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    name = "android_release.apk" if release else "android_debug.apk"
    return data / "godot" / "export_templates" / version / name


def sdk_path():
    for var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if os.environ.get(var):
            return Path(os.environ[var])
    return None


def build_tools():
    return godot.pinned()["android"]["build_tools"]


def java_home():
    if os.environ.get("JAVA_HOME"):
        return Path(os.environ["JAVA_HOME"])
    java = shutil.which("java")
    return Path(java).resolve().parent.parent if java else None


def missing(release=False):
    """What is missing to export, as a list of short reasons (empty when ready)."""
    out = []
    if not godot.binary_path().exists():
        out.append("Godot not installed (tools/setup_godot.sh)")
    if not template_path(release).exists():
        out.append(f"Android template missing at {template_path(release)} "
                   "(setup_godot.sh --android)")
    sdk = sdk_path()
    if sdk is None:
        out.append("ANDROID_HOME is not set")
    elif not (sdk / "build-tools" / build_tools() / "apksigner").exists():
        out.append(f"build-tools {build_tools()} missing in {sdk} "
                   f"(sdkmanager \"build-tools;{build_tools()}\")")
    if java_home() is None or not shutil.which("keytool"):
        out.append("Java (JAVA_HOME and keytool) not found")
    return out


def package_name(game_id):
    """com.tapowl.<id> with '-' as '_' (Java package segment rules)."""
    name = game_id.replace("-", "_")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
        raise ExportError(f"game id {game_id!r} does not make a valid package name")
    return f"com.tapowl.{name}"


def version_code(version):
    """1.2.3 -> 10203 (monotonic while each part stays below 100)."""
    major, minor, patch = (int(x) for x in version.split("."))
    return major * 10000 + minor * 100 + patch


def preset_text(data, abis=DEFAULT_ABIS):
    """export_presets.cfg with one Android preset for the game manifest `data`."""
    unknown = set(abis) - set(ABIS)
    if unknown or not abis:
        raise ExportError(f"unknown or no ABI: {sorted(unknown)}; one of {', '.join(ABIS)}")
    title = data["title"].replace("\\", "\\\\").replace('"', '\\"')
    lines = [
        "[preset.0]", "",
        'name="Android"', 'platform="Android"', "runnable=true",
        'export_filter="all_resources"', 'include_filter=""', 'exclude_filter=""',
        'export_path=""', "", "[preset.0.options]", "",
        "gradle_build/use_gradle_build=false",
    ]
    lines += [f"architectures/{abi}={'true' if abi in abis else 'false'}" for abi in ABIS]
    lines += [
        f"version/code={version_code(data['version'])}",
        f'version/name="{data["version"]}"',
        f'package/unique_name="{package_name(data["id"])}"',
        f'package/name="{title}"',
        "package/signed=true",
        "screen/immersive_mode=true",
        "screen/support_small=true", "screen/support_normal=true",
        "screen/support_large=true", "screen/support_xlarge=true",
        "permissions/internet=false",
        "",
    ]
    return "\n".join(lines)


def debug_keystore():
    """Generate the debug keystore once, in the cache (never in the repo)."""
    path = cache_dir() / "android" / "debug.keystore"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["keytool", "-genkeypair", "-keystore", str(path), "-storepass", KEY_PASS,
                        "-alias", KEY_ALIAS, "-keypass", KEY_PASS, "-keyalg", "RSA",
                        "-keysize", "2048", "-validity", "10000",
                        "-dname", "CN=Android Debug,O=Android,C=US"],
                       check=True, capture_output=True, timeout=120)
    return path


def editor_settings(config_home):
    """Editor settings with the SDK, Java and keystore paths, in an isolated config dir."""
    version = godot.pinned()["version"].split("-")[0]
    major_minor = ".".join(version.split(".")[:2])
    folder = Path(config_home) / "godot"
    folder.mkdir(parents=True, exist_ok=True)
    values = {
        "export/android/android_sdk_path": str(sdk_path()),
        "export/android/java_sdk_path": str(java_home()),
        "export/android/debug_keystore": str(debug_keystore()),
        "export/android/debug_keystore_user": KEY_ALIAS,
        "export/android/debug_keystore_pass": KEY_PASS,
    }
    body = "\n".join(f'{k} = "{v}"' for k, v in values.items())
    (folder / f"editor_settings-{major_minor}.tres").write_text(
        f'[gd_resource type="EditorSettings" format=3]\n\n[resource]\n{body}\n')


def export(game_id, out=None, root=ROOT, abis=DEFAULT_ABIS, release=False, log=None):
    """Export games/<id> to out/<id>.apk; return a size report dict."""
    problems = missing(release)
    if problems:
        raise ExportError("; ".join(problems))
    game_dir = Path(root) / "games" / game_id
    data = manifest.load(game_dir / "game.json")
    out = Path(out or cache_dir() / "android").resolve()
    out.mkdir(parents=True, exist_ok=True)
    apk = out / f"{game_id}.apk"
    apk.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        shutil.copytree(game_dir / "project", project,
                        ignore=shutil.ignore_patterns("build", "export_presets.cfg"))
        (project / "export_presets.cfg").write_text(preset_text(data, abis))
        editor_settings(Path(tmp) / "config")
        env = {"XDG_CONFIG_HOME": str(Path(tmp) / "config")}
        mode = "--export-release" if release else "--export-debug"
        texts = []
        for args in (["--import"], [mode, "Android", str(apk)]):
            code, text = godot.run(args, project, timeout=900, env=env)
            texts.append(text)
            errors = godot.error_lines(text)
            if code != 0 or errors:
                if log:
                    Path(log).write_text("\n".join(texts))
                raise ExportError(f"godot {args[0]} failed (code {code}): {errors[:5]}")
    if log:
        Path(log).parent.mkdir(parents=True, exist_ok=True)
        Path(log).write_text("\n".join(texts))
    if not apk.exists():
        raise ExportError("export produced no APK")
    return {"id": game_id, "apk": str(apk), "bytes": apk.stat().st_size,
            "abis": list(abis), "release": release}


def exportable(root=ROOT):
    """Ids of games at stage verified or later."""
    first = manifest.STAGES.index("verified")
    return [g["id"] for g in registry.load_games(root)
            if manifest.STAGES.index(g["stage"]) >= first]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--out")
    parser.add_argument("--abi", nargs="+", default=list(DEFAULT_ABIS), choices=ABIS)
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args(argv)
    if bool(args.id) == args.all:
        parser.error("give a game id or --all")
    ids = exportable() if args.all else [args.id]
    reports = []
    try:
        for game_id in ids:
            log = ROOT / "games" / game_id / "build" / "logs" / "android.log"
            report = export(game_id, args.out, abis=args.abi, release=args.release, log=log)
            reports.append(report)
            print(f"{game_id}: {report['bytes'] / 1024 / 1024:.1f} MB {report['apk']}")
    except (ExportError, manifest.ManifestError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out, "sizes.json").write_text(json.dumps(reports, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
