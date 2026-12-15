# SPDX-License-Identifier: AGPL-3.0-or-later
"""Run the pinned Godot headless with a timeout.

The full log goes to a file; only error lines and the last lines are printed.

Usage: python3 tools/godot.py [--project DIR] [--timeout S] [--log FILE] [--tail N]
                              [-- godot args...]
Binary: $GODOT_BIN, else the cache path used by tools/setup_godot.sh.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = ROOT / "tools" / "godot-version.json"
ERROR_MARKERS = ("ERROR", "SCRIPT ERROR", "Parse Error", "FATAL", "CrashHandler")
TIMEOUT_CODE = 124


def pinned():
    return json.loads(PIN.read_text())


def binary_path():
    """Return the Godot binary path (may not exist yet)."""
    env = os.environ.get("GODOT_BIN")
    if env:
        return Path(env)
    pin = pinned()
    cache = Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl"))
    return cache / "godot" / pin["version"] / pin["editor"]["binary"]


def slim_dir():
    """Folder of the pinned slim release templates (setup_godot.sh --slim), or None if
    none are pinned. It may not exist yet."""
    pin = pinned()
    slim = pin.get("slim_templates")
    if not slim:
        return None
    cache = Path(os.environ.get("TAPOWL_CACHE", Path.home() / ".cache" / "tapowl"))
    return cache / "godot" / pin["version"] / "slim" / slim["tag"]


def slim_missing():
    """Names of pinned slim template files not downloaded yet (all when none are pinned)."""
    folder = slim_dir()
    if folder is None:
        return ["slim_templates (not pinned)"]
    return [n for n in pinned()["slim_templates"]["files"] if not (folder / n).exists()]


def template_env(stock=False):
    """Extra environment for an export run that uses the slim templates (D-038).

    Godot reads templates from $XDG_DATA_HOME/godot/export_templates/<version>/; this
    links the slim files into a data folder of their own, so the stock templates stay
    untouched. Returns ({}, "stock") when stock is asked or the slim files are missing,
    else (env, "slim"). TAPOWL_REQUIRE_SLIM=1 turns missing slim files into an error.
    """
    if stock:
        return {}, "stock"
    missing = slim_missing()
    if missing:
        if os.environ.get("TAPOWL_REQUIRE_SLIM") == "1":
            raise FileNotFoundError(f"slim templates missing: {missing} "
                                    "(tools/setup_godot.sh --slim)")
        return {}, "stock"
    folder = slim_dir()
    version = pinned()["version"].replace("-", ".")
    data = (folder.parent / (folder.name + "-data")).resolve()  # Godot mishandles ".." here
    target = data / "godot" / "export_templates" / version
    target.mkdir(parents=True, exist_ok=True)
    (target / "version.txt").write_text(version + "\n")
    for name in pinned()["slim_templates"]["files"]:
        link = target / name
        if not link.is_symlink():
            link.unlink(missing_ok=True)
            link.symlink_to(folder / name)
    return {"XDG_DATA_HOME": str(data)}, "slim"


def error_lines(text):
    return [line for line in text.splitlines() if any(m in line for m in ERROR_MARKERS)]


def run(args, project=None, timeout=120, log=None, env=None):
    """Run Godot headless; return (exit_code, log_text).

    exit_code is TIMEOUT_CODE when the run is killed by the timeout.
    env: extra environment variables for this run.
    """
    cmd = [str(binary_path()), "--headless"]
    if project:
        cmd += ["--path", str(project)]
    cmd += list(args)
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, **env} if env else None)
        code, text = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"") + (exc.stderr or b"")
        text = out.decode(errors="replace") if isinstance(out, bytes) else out
        code, text = TIMEOUT_CODE, text + f"\n[godot.py] timeout after {timeout}s\n"
    if log:
        Path(log).parent.mkdir(parents=True, exist_ok=True)
        Path(log).write_text(text)
    return code, text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", help="Godot project directory")
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--log", default="build/logs/godot.log")
    parser.add_argument("--tail", type=int, default=10)
    parser.add_argument("godot_args", nargs="*")
    opts = parser.parse_args(argv)

    if not binary_path().exists():
        print(f"Godot not found at {binary_path()}; run tools/setup_godot.sh", file=sys.stderr)
        return 2
    code, text = run(opts.godot_args, opts.project, opts.timeout, opts.log)
    for line in error_lines(text):
        print(line)
    print("\n".join(text.splitlines()[-opts.tail:]))
    print(f"[godot.py] exit {code}; full log: {opts.log}")
    return code


if __name__ == "__main__":
    sys.exit(main())
