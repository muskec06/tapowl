# Phase 3 / 02 — Emulator smoke test

**Goal:** The APK starts on an Android emulator in Actions and reaches the menu.

**Tasks**
- The kit boot prints one log line when the first screen is shown (e.g. "TAPOWL menu")
  and the level prints "TAPOWL won level N" (already there for sort, D-032).
- tools/android_smoke.py `<id> --apk FILE`: adb install, launch, wait for the menu line in
  logcat (timeout), take one screenshot, fail on a crash, ANR or Godot error line.
- android.yml: an emulator job (KVM on ubuntu runners, one pinned API level and system
  image, portrait phone) runs the smoke test per game; screenshot and logcat as artifacts.
- Optional when cheap: replay the web_plan taps with `adb shell input tap` scaled to the
  emulator screen and expect the win line.

**Done when:** tide-pools reaches the menu on the emulator in Actions (green run); pushed.

**Out of scope:** real devices (D-005), performance profiling.
