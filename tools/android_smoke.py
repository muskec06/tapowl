# SPDX-License-Identifier: AGPL-3.0-or-later
"""Smoke test an APK on a running Android emulator (or device) through adb.

Usage: python3 tools/android_smoke.py <id> --apk FILE [--out DIR] [--no-play]
       python3 tools/android_smoke.py --all --apk-dir DIR [--out DIR] [--no-play]
Installs the APK, starts it, waits for the Godot banner in logcat, then plays the game's
tests/web_plan.gd taps (made for the emulator screen in dp) with `adb shell input tap`
and expects the game's "TAPOWL won level 1" line (D-032); then presses the Android back
button twice: the result screen must go to the menu, the menu must quit (kit Flow.go_back).
A build that asks the age question (kit screen "age", D-067) is played as an adult; then its
data is cleared and it starts once more as a player under 18, which must end the consent
flow without a form. Fails on a crash, an ANR or a Godot error line. Screenshots (adb screencap) and logcat go to DIR (default
games/<id>/build/logs/android_smoke). Runs only where an emulator exists: GitHub Actions
(D-005).
"""

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

import export_android
import godot
import web_play

ROOT = Path(__file__).resolve().parent.parent
BANNER = "Godot Engine v"
WON = "TAPOWL won level"
BACK = "TAPOWL back "  # kit Flow.go_back()
BACK_WAIT = 4.0
START_TIMEOUT = 90  # seconds until the Godot banner
SETTLE = 15.0  # seconds after the banner before the first tap (splash, boot, menu; slow emulator)
IDLE = 30  # seconds to let a freshly booted emulator settle (input devices, app installs)
AGE_WAIT = 6.0  # seconds after the age answer (menu fade, consent update)
CONSENT_TIMEOUT = 40  # seconds until UMP answered
LAUNCHES = 3  # a fresh emulator can relaunch the activity once; Godot then quits itself
# Errors the emulator's software GPU (SwiftShader, few uniforms) causes in Godot's 3D scene
# shader; 2D canvas rendering is not affected. Matched against the error's "at:" line.
EMULATOR_ONLY = ("drivers/gles3/shader_gles3",)


class SmokeError(Exception):
    pass


def adb(*args, timeout=120, check=True):
    proc = subprocess.run(["adb", *args], capture_output=True, timeout=timeout)
    if check and proc.returncode != 0:
        text = (proc.stdout + proc.stderr).decode(errors="replace").strip()
        raise SmokeError(f"adb {' '.join(args)}: {text[-400:]}")
    return proc.stdout


def screen(size_text, density_text):
    """(width px, height px, density dpi) from `wm size` and `wm density` output."""
    sizes = re.findall(r"(\d+)x(\d+)", size_text)
    dens = re.findall(r"\d+", density_text)
    if not sizes or not dens:
        raise SmokeError(f"cannot read screen size/density: {size_text!r} {density_text!r}")
    w, h = (int(v) for v in sizes[-1])  # the override, when present, comes last
    return w, h, int(dens[-1])


def phone_dp(width, height, density):
    """Screen size in dp, the unit web_plan.gd calls CSS px."""
    return round(width * 160 / density), round(height * 160 / density)


def to_px(plan, density):
    """Plan steps with taps converted from dp to screen pixels."""
    scale = density / 160
    steps = []
    for step in plan["steps"]:
        step = dict(step)
        if "tap" in step:
            step["tap"] = [round(step["tap"][0] * scale), round(step["tap"][1] * scale)]
        steps.append(step)
    return {**plan, "steps": steps}


def problems(log, package, expect_win=True):
    """Why a run failed, from logcat text."""
    out = []
    if BANNER not in log:
        out.append("Godot did not start (no engine banner in logcat)")
    if re.search(r"FATAL EXCEPTION|Fatal signal \d+", log):
        out.append("crash: " + next(l for l in log.splitlines()
                                    if re.search(r"FATAL EXCEPTION|Fatal signal", l)).strip())
    if f"ANR in {package}" in log:
        out.append(f"ANR in {package}")
    out += [f"godot: {e}" for e in godot_errors(log)[:3]]
    if expect_win and WON not in log:
        out.append("level 1 was not won by the scripted taps")
    return out


def consent_line(log):
    """The kit's consent result from logcat ("not_required via ump"), or ""."""
    found = re.findall(r"tapowl-consent: (.+?)\s*$", log, re.M)
    return found[-1] if found else ""


def age_buttons(log):
    """{"under_18": (x, y), "adult": (x, y)} in pixels from the kit's age screen, or {}."""
    found = re.findall(r"TAPOWL age under_18=(\d+),(\d+) adult=(\d+),(\d+)", log)
    if not found:
        return {}
    v = [int(n) for n in found[-1]]
    return {"under_18": (v[0], v[1]), "adult": (v[2], v[3])}


def godot_errors(log):
    """Godot error/warning lines from logcat, minus the known emulator-only ones."""
    lines = [l for l in log.splitlines() if re.search(r"/godot\s*\(", l)]
    errors = []
    for i, line in enumerate(lines):
        if not any(m in line for m in godot.ERROR_MARKERS):
            continue
        at = next((l for l in lines[i + 1:i + 5] if "at: " in l), "")
        if any(known in at for known in EMULATOR_ONLY):
            continue
        errors.append(line.split("):", 1)[-1].strip())
    return errors


def back_problems(log, quit_ok):
    """Problems of the back button run: result -> menu, then menu -> quit."""
    out = []
    if BACK + "menu" not in log:
        out.append("back button on the result screen did not go to the menu")
    if BACK + "quit" not in log or not quit_ok:
        out.append("back button on the menu did not quit")
    return out


def _alive(package):
    return bool(adb("shell", "pidof", package, check=False).strip())


def _logcat():
    return adb("logcat", "-d", "-v", "brief").decode(errors="replace")


def _launch(package):
    for _ in range(LAUNCHES):
        adb("shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")
        deadline = time.time() + START_TIMEOUT
        while BANNER not in _logcat() and time.time() < deadline:
            time.sleep(2)
        time.sleep(SETTLE)
        if _alive(package):
            break


def _answer_age(answer, shot):
    """Tap the answer when the age screen is shown; False when the build does not ask."""
    buttons = age_buttons(_logcat())
    if not buttons:
        return False
    shot(f"age-{answer}")
    adb("shell", "input", "tap", *(str(v) for v in buttons[answer]))
    time.sleep(AGE_WAIT)
    return True


def _under_age_run(package, out, shot):
    """Fresh start as a player under 18; returns (problems, consent text)."""
    adb("shell", "pm", "clear", package)
    adb("logcat", "-c")
    _launch(package)
    asked = _answer_age("under_18", shot)
    deadline = time.time() + CONSENT_TIMEOUT
    while asked and not consent_line(_logcat()) and time.time() < deadline:
        time.sleep(2)
    time.sleep(AGE_WAIT)  # an allowed ad starts loading
    shot("under-18")
    alive = _alive(package)
    log = _logcat()
    (Path(out) / "logcat-under-18.txt").write_text(log)
    adb("shell", "am", "force-stop", package, check=False)
    found = problems(log, package, expect_win=False)
    if not alive:
        found.append("app is not running")
    if not asked:
        found.append("no age question after clearing the data")
    consent = consent_line(log)
    if not consent:
        found.append("no consent result")
    ads = "ads started" if "tapowl-ads: admob started" in log else "no ads"
    return [f"under 18: {p}" for p in found], f"{consent}, {ads}"


def run(game_id, apk, out=None, play=True, root=ROOT):
    """Install, start and play one game; return {"problems", "shots", "log"}."""
    out = Path(out or Path(root) / "games" / game_id / "build" / "logs" / "android_smoke")
    out.mkdir(parents=True, exist_ok=True)
    package = export_android.package_name(game_id)
    w, h, density = screen(adb("shell", "wm", "size").decode(),
                           adb("shell", "wm", "density").decode())
    plan = None
    if play:
        plan = to_px(web_play.make_plan(game_id, root=root, phone=phone_dp(w, h, density)),
                     density)
    # Godot (make_plan) stops the adb server on exit (shutdown_adb_on_exit): reconnect.
    adb("start-server")
    adb("wait-for-device", timeout=120)
    adb("install", "-r", "-t", str(apk), timeout=300)
    adb("logcat", "-c")
    # Skip Android's one-time "Viewing full screen" hint so it does not cover the game.
    adb("shell", "settings", "put", "secure", "immersive_mode_confirmations", "confirmed",
        check=False)
    adb("shell", "settings", "put", "global", "hide_error_dialogs", "1", check=False)
    time.sleep(IDLE)
    _launch(package)
    shots = []

    def shot(name):
        path = out / f"{name}.png"
        path.write_bytes(adb("exec-out", "screencap", "-p"))
        shots.append(str(path))

    asks_age = _answer_age("adult", shot)
    if plan:
        for step in plan["steps"]:
            if "tap" in step:
                adb("shell", "input", "tap", str(step["tap"][0]), str(step["tap"][1]))
            if "wait" in step:
                time.sleep(step["wait"] / 1000)
            if "shot" in step:
                shot(step["shot"])
        time.sleep(2)
        # Android back button (kit Flow.go_back): result -> menu, then menu -> quit.
        adb("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(BACK_WAIT)
        shot("back-to-menu")
        alive = _alive(package)
        adb("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(BACK_WAIT)
        quit_ok = not _alive(package)
    else:
        shot("menu")
        alive = _alive(package)
    log = _logcat()
    (out / "logcat.txt").write_text(log)
    adb("shell", "am", "force-stop", package, check=False)
    found = problems(log, package, expect_win=bool(plan and plan.get("moves")))
    if not alive:
        found.append("app is not running at the end of the run")
    if plan:
        found += back_problems(log, quit_ok)
    consent = consent_line(log)
    if asks_age:
        more, under = _under_age_run(package, out, shot)
        found += more
        consent += f"; under 18: {under}"
    return {"problems": found, "consent": consent,
            "shots": shots, "screen": [w, h, density]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("id", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--apk", help="APK of the game (with id)")
    parser.add_argument("--apk-dir", help="folder with <id>.apk files (with --all)")
    parser.add_argument("--out")
    parser.add_argument("--no-play", action="store_true", help="only start and screenshot")
    args = parser.parse_args(argv)
    if bool(args.id) == args.all or (args.id and not args.apk) or (args.all and not args.apk_dir):
        parser.error("give <id> --apk FILE or --all --apk-dir DIR")
    jobs = ([(args.id, Path(args.apk))] if args.id else
            [(g, Path(args.apk_dir) / f"{g}.apk") for g in export_android.exportable()])
    failed = False
    lines = []
    for game_id, apk in jobs:
        out = Path(args.out) / game_id if args.out else None
        try:
            result = run(game_id, apk, out, play=not args.no_play)
        except (SmokeError, web_play.PlayError, subprocess.TimeoutExpired) as exc:
            result = {"problems": [str(exc)], "shots": []}
        status = "FAIL" if result["problems"] else "PASS"
        failed |= bool(result["problems"])
        ok = "started" if args.no_play else "started, level 1 won"
        if result.get("consent"):
            ok += f", consent {result['consent']}"
        lines.append(f"{status} android {game_id} {result.get('screen', '')} "
                     f"{'; '.join(result['problems']) or ok}")
        print(lines[-1])
    if args.out:
        # The CI emulator can hang on shutdown after the test; the workflow reads this file.
        Path(args.out).mkdir(parents=True, exist_ok=True)
        (Path(args.out) / "result.txt").write_text("\n".join(lines) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
