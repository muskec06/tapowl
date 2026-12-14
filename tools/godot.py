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
