# SPDX-License-Identifier: AGPL-3.0-or-later
"""Export games as Android APKs (non-gradle, debug-signed).

Usage: python3 tools/export_android.py <id> [--out DIR] [--abi ABI ...] [--release] [--aab] [--stock]
       python3 tools/export_android.py --all --out DIR [--abi ABI ...] [--aab] [--stock]
<id>: export one game to DIR/<id>.apk (default $TAPOWL_CACHE/android).
--all: every game at stage "verified" or later.
--abi: arm64-v8a, armeabi-v7a, x86_64 (emulator), x86; default arm64-v8a armeabi-v7a.
--release: release template, still signed with the debug key (no release key before
Phase 7, D-006).
Templates: the slim release templates when downloaded (setup_godot.sh --slim, D-038);
they hold only release builds, so slim exports are always release exports signed with
the debug key. --stock: the stock templates (debug unless --release).
Store candidates (game.json release.android_plugins, D-054) get the pinned ad and billing
plugins (tools/plugins.py install into the copy); they always use the gradle build,
for APKs too, and Google's public AdMob test IDs.
--store: AdMob IDs from the GitHub Secrets ADMOB_APP_ID_<GAME>, ADMOB_INTERSTITIAL_<GAME>,
ADMOB_REWARDED_<GAME> (environment); fails on test IDs, and other builds fail on real ones.
--upload-key (implied by --store): sign with ANDROID_UPLOAD_KEYSTORE (base64),
ANDROID_UPLOAD_KEYSTORE_PASSWORD and ANDROID_UPLOAD_KEY_ALIAS (environment, passed to
Godot as GODOT_ANDROID_KEYSTORE_RELEASE_*); the result must be signed by that key.
--aab: Android App Bundle through Godot's gradle build (android_source.zip installed into
the temporary copy; Gradle and its libraries download from the network), then the pinned
bundletool builds the device APK set from it and reports download sizes per ABI.
Needs: tools/setup_godot.sh --android, an Android SDK in $ANDROID_HOME with the pinned
build-tools, and Java ($JAVA_HOME or java on PATH). The project is copied to a temporary
folder with a generated Android preset, so the game folder is never changed.
"""

import argparse
import base64
import json
import os
import re
import shutil
import hashlib
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import godot
import kit_sync
import manifest
import plugins
import registry

ROOT = Path(__file__).resolve().parent.parent
ABIS = ("arm64-v8a", "armeabi-v7a", "x86_64", "x86")
DEFAULT_ABIS = ("arm64-v8a", "armeabi-v7a")
KEY_ALIAS = "androiddebugkey"
KEY_PASS = "android"  # the public, well-known Android debug key password
# Error lines Godot prints that do not mean a failed export (checked by the output file).
BENIGN = ('EditorSettings not instantiated yet when getting setting '
          '"export/android/shutdown_adb_on_exit"',)


class ExportError(Exception):
    pass


def cache_dir():
    return Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl"))


def template_path(release=False, name=None):
    version = godot.pinned()["version"].replace("-", ".")
    data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    name = name or ("android_release.apk" if release else "android_debug.apk")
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


def missing(release=False, aab=False, slim=False):
    """What is missing to export, as a list of short reasons (empty when ready).
    slim: the slim templates are used (checked by godot.template_env)."""
    out = []
    if not godot.binary_path().exists():
        out.append("Godot not installed (tools/setup_godot.sh)")
    template = template_path(release, "android_source.zip" if aab else None)
    if not slim and not template.exists():
        out.append(f"Android template missing at {template} (setup_godot.sh --android)")
    sdk = sdk_path()
    if sdk is None:
        out.append("ANDROID_HOME is not set")
    elif not (sdk / "build-tools" / build_tools() / "apksigner").exists():
        out.append(f"build-tools {build_tools()} missing in {sdk} "
                   f"(sdkmanager \"build-tools;{build_tools()}\")")
    elif aab and not (sdk / "platforms" / godot.pinned()["android"]["platform"]).exists():
        platform = godot.pinned()["android"]["platform"]
        out.append(f"{platform} missing in {sdk} (sdkmanager \"platforms;{platform}\")")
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


def uses_plugins(data):
    """True for a store candidate whose Android builds carry the pinned plugins."""
    return (data.get("release") or {}).get("android_plugins") is True


# UMP debug geography for emulator builds (the CI smoke runs "outside the EEA").
DEBUG_GEOGRAPHY = "not_eea"
# Players under 18 are tested as EEA users: UMP must answer without a consent form.
DEBUG_GEOGRAPHY_UNDER_AGE = "eea"
# Google's public AdMob test IDs (Android); every build but a store build uses them.
TEST_PUBLISHER = "ca-app-pub-3940256099942544"
TEST_ADS = {"app_id": "ca-app-pub-3940256099942544~3347511713",
            "interstitial": "ca-app-pub-3940256099942544/1033173712",
            "rewarded": "ca-app-pub-3940256099942544/5224354917"}
SECRET_NAMES = {"app_id": "ADMOB_APP_ID_{}", "interstitial": "ADMOB_INTERSTITIAL_{}",
                "rewarded": "ADMOB_REWARDED_{}"}


def secret_names(game_id):
    """GitHub Secret (environment variable) names of a game's AdMob IDs (RELEASE.md)."""
    key = re.sub(r"[^A-Z0-9]", "_", game_id.upper())
    return {kind: name.format(key) for kind, name in SECRET_NAMES.items()}


def check_ad_ids(ids, store):
    """Store builds must ship real IDs, every other build Google's test IDs."""
    is_test = {kind: value.startswith(TEST_PUBLISHER) for kind, value in ids.items()}
    if store and any(is_test.values()):
        raise ExportError("store build with AdMob test IDs: "
                          + ", ".join(k for k, t in is_test.items() if t))
    if not store and not all(is_test.values()):
        raise ExportError("non-store build with real AdMob IDs: "
                          + ", ".join(k for k, t in is_test.items() if not t))
    pattern = re.compile(r"^ca-app-pub-\d{16}[~/]\d{10}$")
    bad = [k for k, v in ids.items() if not pattern.match(v)
           or (k == "app_id") != ("~" in v)]
    if bad:
        raise ExportError(f"malformed AdMob ID: {', '.join(bad)}")
    return ids


def ad_ids(game_id, store=False, env=None):
    """AdMob IDs for a build: secrets from the environment for a store build, else test
    IDs. Values are never printed (D-006)."""
    if not store:
        return check_ad_ids(dict(TEST_ADS), store)
    env = os.environ if env is None else env
    names = secret_names(game_id)
    missing_names = [n for n in names.values() if not env.get(n)]
    if missing_names:
        raise ExportError(f"store build needs GitHub Secrets: {', '.join(missing_names)}")
    return check_ad_ids({kind: env[n].strip() for kind, n in names.items()}, store)


def project_settings(project_godot, values):
    """Add {"section/key": value} settings to a project.godot copy (strings quoted)."""
    path = Path(project_godot)
    lines = path.read_text(encoding="utf-8").rstrip("\n").split("\n")
    by_section = {}
    for full, value in values.items():
        section, key = full.split("/", 1)
        by_section.setdefault(section, []).append(f"{key}={json.dumps(value)}")
    for section, entries in by_section.items():
        header = f"[{section}]"
        if header in lines:
            at = lines.index(header) + 1
            lines[at:at] = ([""] if at < len(lines) and lines[at] != "" else []) + entries
        else:
            lines += ["", header, ""] + entries
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def candidate_settings(game_id, abis, store=False):
    """Project settings a store candidate's export copy gets: AdMob IDs (test or store)
    and, for emulator builds, the UMP debug geography."""
    ids = ad_ids(game_id, store)
    values = {"admob/general/android/app_id": ids["app_id"],
              "tapowl/ads/interstitial_unit": ids["interstitial"],
              "tapowl/ads/rewarded_unit": ids["rewarded"]}
    if list(abis) == ["x86_64"]:
        values["tapowl/consent/debug_geography"] = DEBUG_GEOGRAPHY
        values["tapowl/consent/debug_geography_under_age"] = DEBUG_GEOGRAPHY_UNDER_AGE
    return values


def preset_text(data, abis=DEFAULT_ABIS, aab=False, keystore=None, gradle=False):
    """export_presets.cfg with one Android preset for the game manifest `data`.
    aab: gradle build with the App Bundle format (export_format 1).
    gradle: gradle build also for an APK (needed by Android plugins).
    keystore: release keystore path (the debug key until Phase 7)."""
    unknown = set(abis) - set(ABIS)
    if unknown or not abis:
        raise ExportError(f"unknown or no ABI: {sorted(unknown)}; one of {', '.join(ABIS)}")
    title = data["title"].replace("\\", "\\\\").replace('"', '\\"')
    lines = [
        "[preset.0]", "",
        'name="Android"', 'platform="Android"', "runnable=true",
        'export_filter="all_resources"', 'include_filter=""',
        f'exclude_filter="{", ".join(kit_sync.EXPORT_EXCLUDE)}"',
        'export_path=""', "", "[preset.0.options]", "",
        f"gradle_build/use_gradle_build={'true' if aab or gradle else 'false'}",
        f"gradle_build/export_format={1 if aab else 0}",
    ]
    lines += [f"architectures/{abi}={'true' if abi in abis else 'false'}" for abi in ABIS]
    lines += [
        f"version/code={version_code(data['version'])}",
        f'version/name="{data["version"]}"',
        f'package/unique_name="{package_name(data["id"])}"',
        f'package/name="{title}"',
        "package/signed=true",
        f'keystore/release="{keystore}"' if keystore else 'keystore/release=""',
        f'keystore/release_user="{KEY_ALIAS if keystore else ""}"',
        f'keystore/release_password="{KEY_PASS if keystore else ""}"',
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


UPLOAD_ENV = {"keystore": "ANDROID_UPLOAD_KEYSTORE", "password": "ANDROID_UPLOAD_KEYSTORE_PASSWORD",
              "alias": "ANDROID_UPLOAD_KEY_ALIAS", "key_password": "ANDROID_UPLOAD_KEY_PASSWORD"}


def upload_key(folder, env=None):
    """The upload keystore from GitHub Secrets (environment): decoded into `folder`
    (a temporary directory), returned as {path, alias, password}. Values are never
    printed (D-006). The key password must equal the keystore password (PKCS12)."""
    env = os.environ if env is None else env
    missing_names = [UPLOAD_ENV[k] for k in ("keystore", "password", "alias")
                     if not env.get(UPLOAD_ENV[k])]
    if missing_names:
        raise ExportError(f"upload signing needs GitHub Secrets: {', '.join(missing_names)}")
    key_password = env.get(UPLOAD_ENV["key_password"])
    if key_password and key_password != env[UPLOAD_ENV["password"]]:
        raise ExportError("ANDROID_UPLOAD_KEY_PASSWORD differs from the keystore password; "
                          "Godot signs with one password (use a PKCS12 keystore)")
    try:
        raw = base64.b64decode("".join(env[UPLOAD_ENV["keystore"]].split()), validate=True)
        if not raw:
            raise ValueError
    except (ValueError, TypeError):
        raise ExportError("ANDROID_UPLOAD_KEYSTORE is not base64") from None
    path = Path(folder) / "upload.keystore"
    path.write_bytes(raw)
    path.chmod(0o600)
    return {"path": str(path), "alias": env[UPLOAD_ENV["alias"]],
            "password": env[UPLOAD_ENV["password"]]}


def signing_env(key):
    """Godot reads the release keystore from these variables, so no password is written
    into export_presets.cfg."""
    return {"GODOT_ANDROID_KEYSTORE_RELEASE_PATH": key["path"],
            "GODOT_ANDROID_KEYSTORE_RELEASE_USER": key["alias"],
            "GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD": key["password"]}


def _sha256_lines(text):
    return {m.upper() for m in re.findall(r"SHA256:\s*([0-9A-Fa-f:]{95})", text)}


def keystore_sha256(key):
    """SHA-256 certificate fingerprint of the key in a keystore."""
    run = subprocess.run(["keytool", "-list", "-v", "-keystore", key["path"], "-alias", key["alias"],
                          "-storepass:env", "TAPOWL_KS_PASS"], capture_output=True, text=True,
                         timeout=60, env={**os.environ, "TAPOWL_KS_PASS": key["password"]})
    found = _sha256_lines(run.stdout)
    if run.returncode != 0 or len(found) != 1:
        raise ExportError("cannot read the upload key certificate (alias or password wrong?)")
    return found.pop()


def signer_sha256(archive):
    """SHA-256 fingerprints of the certificates that signed an AAB or APK (jar signing)."""
    run = subprocess.run(["keytool", "-printcert", "-jarfile", str(archive)],
                         capture_output=True, text=True, timeout=60)
    return _sha256_lines(run.stdout)


def check_signed(archive, key):
    """The archive is signed by exactly the upload key (not the debug key)."""
    signers = signer_sha256(archive)
    want = keystore_sha256(key)
    if signers != {want}:
        raise ExportError(f"{Path(archive).name} is not signed by the upload key "
                          f"({len(signers)} signer(s) found)")
    return want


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


def bundletool():
    """The pinned bundletool jar, downloaded once into the cache and checked."""
    pin = godot.pinned()["android"]["bundletool"]
    path = cache_dir() / "bundletool" / f"bundletool-{pin['version']}.jar"
    if not path.exists() or hashlib.sha256(path.read_bytes()).hexdigest() != pin["sha256"]:
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(pin["url"], headers={"User-Agent": "tapowl-setup"})
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = resp.read()
        if hashlib.sha256(data).hexdigest() != pin["sha256"]:
            raise ExportError("bundletool checksum mismatch")
        path.write_bytes(data)
    return path


def parse_sizes(csv_text):
    """bundletool get-size CSV (ABI,MIN,MAX) -> {abi: max download bytes}."""
    rows = [line.split(",") for line in csv_text.strip().splitlines()]
    if not rows or [c.upper() for c in rows[0][-2:]] != ["MIN", "MAX"]:
        raise ExportError(f"unexpected bundletool size output: {csv_text[:200]!r}")
    return {row[0]: int(row[-1]) for row in rows[1:]}


def bundle_sizes(aab):
    """Build the device APK set from an AAB (proves it is valid); return per-ABI sizes."""
    jar = str(bundletool())
    with tempfile.TemporaryDirectory() as tmp:
        apks = Path(tmp) / "app.apks"
        steps = [
            ["build-apks", f"--bundle={aab}", f"--output={apks}", f"--ks={debug_keystore()}",
             f"--ks-pass=pass:{KEY_PASS}", f"--ks-key-alias={KEY_ALIAS}",
             f"--key-pass=pass:{KEY_PASS}"],
            ["get-size", "total", f"--apks={apks}", "--dimensions=ABI"],
        ]
        for args in steps:
            proc = subprocess.run(["java", "-jar", jar, *args], capture_output=True, text=True,
                                  timeout=600)
            if proc.returncode != 0:
                raise ExportError(f"bundletool {args[0]} failed: {proc.stderr.strip()[-400:]}")
        return parse_sizes(proc.stdout)


def export(game_id, out=None, root=ROOT, abis=DEFAULT_ABIS, release=False, log=None,
           aab=False, stock=False, store=False, upload=False):
    """Export games/<id> to out/<id>.apk (or .aab); return a size report dict.
    upload: sign with the upload key from GitHub Secrets (store implies it)."""
    upload = upload or store
    try:
        template_env, kind = godot.template_env(stock)
    except FileNotFoundError as exc:
        raise ExportError(str(exc)) from None
    if kind == "slim":
        release = True
    problems = missing(release, aab, slim=kind == "slim")
    if problems:
        raise ExportError("; ".join(problems))
    game_dir = Path(root) / "games" / game_id
    data = manifest.load(game_dir / "game.json")
    gradle = aab or uses_plugins(data)
    if store and not uses_plugins(data):
        raise ExportError(f"{game_id} is not a store candidate (stage.py candidate)")
    problems = [] if aab or not gradle else missing(release, True, slim=kind == "slim")
    if problems:
        raise ExportError("; ".join(problems))
    out = Path(out or cache_dir() / "android").resolve()
    out.mkdir(parents=True, exist_ok=True)
    apk = out / f"{game_id}.{'aab' if aab else 'apk'}"
    apk.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        shutil.copytree(game_dir / "project", project,
                        ignore=shutil.ignore_patterns("build", "export_presets.cfg"))
        key = upload_key(tmp) if upload else None
        if upload:
            release = True
        keystore = str(debug_keystore()) if release and not upload else None
        (project / "export_presets.cfg").write_text(
            preset_text(data, abis, aab, keystore, gradle=gradle))
        installed = []
        if uses_plugins(data):
            try:
                installed = plugins.install(project, log=lambda _: None)
            except (plugins.PluginError, OSError) as exc:
                raise ExportError(f"plugins: {exc}") from None
            project_settings(project / "project.godot", candidate_settings(game_id, abis, store))
        editor_settings(Path(tmp) / "config")
        env = {"XDG_CONFIG_HOME": str(Path(tmp) / "config"), **template_env}
        if key:
            env.update(signing_env(key))
        mode = "--export-release" if release else "--export-debug"
        export_args = [mode, "Android", str(apk)]
        if gradle:
            export_args = ["--install-android-build-template"] + export_args
        texts = []
        for args in (["--import"], export_args):
            code, text = godot.run(args, project, timeout=1800, env=env)
            if gradle and code != 0 and "could not resolve" in text.lower():
                # Gradle plugin/library downloads fail now and then: retry once.
                code, text = godot.run(args, project, timeout=1800, env=env)
            texts.append(text)
            errors = [e for e in godot.error_lines(text) if not any(k in e for k in BENIGN)]
            if code != 0 or errors:
                if log:
                    Path(log).parent.mkdir(parents=True, exist_ok=True)
                    Path(log).write_text("\n".join(texts))
                tail = "\n".join(text.splitlines()[-25:])
                raise ExportError(f"godot {' '.join(args[:2])} failed (code {code}): "
                                  f"{errors[:5]}\n--- last lines ---\n{tail}")
        signer = check_signed(apk, key) if key and apk.exists() else None
    if log:
        Path(log).parent.mkdir(parents=True, exist_ok=True)
        Path(log).write_text("\n".join(texts))
    if not apk.exists():
        raise ExportError(f"export produced no {apk.suffix[1:].upper()}")
    report = {"id": game_id, "apk": str(apk), "bytes": apk.stat().st_size,
              "abis": list(abis), "release": release, "format": apk.suffix[1:],
              "templates": kind, "plugins": installed,
              "version_code": version_code(data["version"]),
              "signed_by": "upload key " + signer[:23] if signer else "debug key"}
    if aab:
        report["download"] = bundle_sizes(apk)
    return report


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
    parser.add_argument("--aab", action="store_true", help="App Bundle via the gradle build")
    parser.add_argument("--stock", action="store_true", help="stock templates, not the slim ones")
    parser.add_argument("--store", action="store_true",
                        help="store build: AdMob IDs and upload key from GitHub Secrets")
    parser.add_argument("--upload-key", action="store_true",
                        help="sign with the upload key from GitHub Secrets (test AdMob IDs)")
    args = parser.parse_args(argv)
    if bool(args.id) == args.all:
        parser.error("give a game id or --all")
    ids = exportable() if args.all else [args.id]
    reports = []
    try:
        for game_id in ids:
            log = ROOT / "games" / game_id / "build" / "logs" / "android.log"
            report = export(game_id, args.out, abis=args.abi, release=args.release, log=log,
                            aab=args.aab, stock=args.stock, store=args.store,
                            upload=args.upload_key)
            reports.append(report)
            extra = "".join(f", {abi} download {n / 1048576:.1f} MB"
                            for abi, n in report.get("download", {}).items())
            extra += f", plugins: {', '.join(report['plugins'])}" if report["plugins"] else ""
            print(f"{game_id}: {report['bytes'] / 1048576:.1f} MB {report['apk']}{extra}"
                  f" ({report['templates']} templates)")
    except (ExportError, manifest.ManifestError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out, "sizes.json").write_text(json.dumps(reports, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
