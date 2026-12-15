# SPDX-License-Identifier: AGPL-3.0-or-later
"""Print the SCons arguments of the slim template profile, or its hash.

Usage: python3 tools/slim/scons_args.py web
       python3 tools/slim/scons_args.py android --arch arm64
       python3 tools/slim/scons_args.py --hash
The hash (profile + pinned Godot version) names the release that holds the templates.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = HERE / "profile.json"
PIN = HERE.parent / "godot-version.json"


def load():
    return json.loads(PROFILE.read_text())


def args(platform, arch=None, profile=None):
    """SCons arguments for platform ("web" or "android")."""
    profile = profile or load()
    if platform not in profile["platforms"]:
        raise ValueError(f"unknown platform {platform!r}")
    out = [f"platform={platform}"]
    out += [f"{k}={v[0]}" for k, v in profile["common"].items()]
    out += [f"module_{name}_enabled=yes" for name in profile["modules"]]
    out += [f"{k}={v[0]}" for k, v in profile["platforms"][platform].items()]
    if arch:
        out.append(f"arch={arch}")
    return out


def profile_hash():
    """Short hash of the profile and the pinned Godot version."""
    data = PROFILE.read_bytes() + json.loads(PIN.read_text())["version"].encode()
    return hashlib.sha256(data).hexdigest()[:10]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("platform", nargs="?")
    parser.add_argument("--arch")
    parser.add_argument("--hash", action="store_true")
    opts = parser.parse_args(argv)
    if opts.hash:
        print(profile_hash())
        return 0
    if not opts.platform:
        parser.error("give a platform or --hash")
    print(" ".join(args(opts.platform, opts.arch)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
