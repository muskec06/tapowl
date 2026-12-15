# SPDX-License-Identifier: AGPL-3.0-or-later
"""Convert and check game audio: short mono OGG Vorbis (PROJECT.md section 7).

Usage: python3 tools/audio.py convert SRC DST.ogg [--kind sfx|music]
       python3 tools/audio.py check FILE.ogg [--kind sfx|music]
convert: any ffmpeg-readable file -> mono 44.1 kHz OGG Vorbis, leading/trailing silence
trimmed, peak normalized to PEAK_DB. check: the rules the assets gate applies.
Needs ffmpeg and ffprobe (on the GitHub runner image; apt install ffmpeg elsewhere).
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RATE = 44100
PEAK_DB = -1.0          # normalized peak
PEAK_LIMIT_DB = -0.5    # check: louder than this clips on some devices
SILENT_DB = -40.0       # check: a file whose peak is below this is silence
MAX_SECONDS = {"sfx": 2.0, "music": 60.0}
QUALITY = {"sfx": "4", "music": "3"}  # libvorbis -q (about 128 / 112 kbit/s stereo)
TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-50dB,areverse")


class AudioError(Exception):
    pass


def tools_ready():
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def _run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise AudioError(f"{cmd[0]} failed: {proc.stderr.strip()[-300:]}")
    return proc


def probe(path):
    """{"codec", "channels", "rate", "seconds"} of an audio file."""
    out = _run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                "stream=codec_name,channels,sample_rate:format=duration,format_name",
                "-of", "json", str(path)]).stdout
    data = json.loads(out)
    if not data.get("streams"):
        raise AudioError(f"{path}: no audio stream")
    stream = data["streams"][0]
    return {"codec": stream["codec_name"], "channels": int(stream["channels"]),
            "rate": int(stream["sample_rate"]), "seconds": float(data["format"]["duration"]),
            "container": data["format"]["format_name"]}


def peak_db(path, filters=None):
    """Peak level in dBFS (ffmpeg volumedetect)."""
    chain = f"{filters},volumedetect" if filters else "volumedetect"
    text = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", chain,
                 "-f", "null", "-"]).stderr
    match = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", text)
    if not match:  # nothing left to measure (e.g. all of it trimmed as silence)
        return float("-inf")
    return float("-inf") if match.group(1) == "-inf" else float(match.group(1))


def convert(src, dst, kind="sfx"):
    """Write dst (OGG Vorbis, mono, RATE) from src: trimmed and peak normalized."""
    if kind not in MAX_SECONDS:
        raise AudioError(f"kind must be one of {', '.join(MAX_SECONDS)}")
    if not tools_ready():
        raise AudioError("ffmpeg/ffprobe not found (apt install ffmpeg)")
    trim = TRIM if kind == "sfx" else ""
    # Downmix and resample first, so the peak is measured on what gets encoded.
    trim = ",".join(f for f in (f"aresample={RATE}", "pan=mono|c0=0.5*c0+0.5*c1"
                                if probe(src)["channels"] == 2 else "", trim) if f)
    peak = peak_db(src, trim)
    if peak == float("-inf") or peak < SILENT_DB:
        raise AudioError(f"{src}: silent (peak {peak} dB)")
    gain = PEAK_DB - peak
    filters = ",".join(f for f in (trim, f"volume={gain:.2f}dB") if f)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        part = Path(tmp) / "out.ogg"
        _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-af",
              filters, "-ac", "1", "-ar", str(RATE), "-c:a", "libvorbis", "-q:a", QUALITY[kind],
              "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(part)])
        shutil.move(part, dst)
    problems = check(dst, kind)
    if problems:
        raise AudioError(f"{dst.name}: " + "; ".join(problems))
    return probe(dst)


def check(path, kind="sfx"):
    """Problems of an OGG file for the asset gate (empty when fine)."""
    try:
        info = probe(path)
        peak = peak_db(path)
    except (AudioError, ValueError, KeyError) as exc:
        return [str(exc)]
    out = []
    if info["codec"] != "vorbis" or "ogg" not in info["container"]:
        out.append(f"not OGG Vorbis ({info['container']}/{info['codec']})")
    if info["channels"] != 1:
        out.append(f"{info['channels']} channels (mono expected)")
    if info["rate"] != RATE:
        out.append(f"{info['rate']} Hz ({RATE} expected)")
    limit = MAX_SECONDS.get(kind, MAX_SECONDS["sfx"])
    if info["seconds"] > limit + 0.05:
        out.append(f"{info['seconds']:.2f} s > {limit:.0f} s for {kind}")
    if peak < SILENT_DB:
        out.append(f"silent (peak {peak} dB)")
    elif peak > PEAK_LIMIT_DB:
        out.append(f"peak {peak} dB > {PEAK_LIMIT_DB} dB (clips)")
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["convert", "check"])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--kind", default="sfx", choices=sorted(MAX_SECONDS))
    args = parser.parse_args(argv)
    try:
        if args.action == "convert":
            if len(args.files) != 2:
                parser.error("convert needs SRC and DST")
            info = convert(args.files[0], args.files[1], args.kind)
            print(f"{args.files[1]}: {info['seconds']:.2f} s, {Path(args.files[1]).stat().st_size} bytes")
            return 0
        failed = False
        for f in args.files:
            problems = check(f, args.kind)
            failed |= bool(problems)
            print(f"{'FAIL' if problems else 'PASS'} {f} {'; '.join(problems)}")
        return 1 if failed else 0
    except AudioError as exc:
        print(f"audio: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
