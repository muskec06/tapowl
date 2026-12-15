# Report — phase-3 interim (2026-12-15)

## Summary
Tide Pools now builds as a debug APK and AAB in GitHub Actions, starts on an Android
emulator and wins level 1 from scripted taps; every build reports its size, and the stock
Godot templates are over the new download budgets.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-android-apk | export_android.py, android.yml, pinned Android templates, app icons | b810ea9 |
| 02-emulator-smoke | android_smoke.py on an API 30 emulator: level 1 won | 14130e0 |
| 03-aab-build | gradle AAB, bundletool per-ABI download sizes | 2c1757a |
| 04-size-budget | size.py, game.json size block, budget warnings, job summaries | eddcddc |

## Numbers
- Steps: 4/8
- Tool tests: all green with Godot; CI: ci, web and android green
- Games: 1 (tide-pools at demo)
- Sizes: web download 9.3 MB (gzip); APK 53.2 MB; AAB 53.1 MB; Play download 26.3 MB
  (arm64-v8a) / 29.1 MB (armeabi-v7a); budgets 8 MB web, 20 MB Android

## Decisions taken
- D-033 non-gradle APK from a temporary project copy; SDK from the runner image
- D-034 emulator smoke test replays the web plan and must see the win line
- D-035 AAB via the gradle template, checked with bundletool
- D-036 size.py, budgets as warnings until phase-3/06

## Problems and risks
- No Android SDK in the session container (the license step was refused here); Android
  checks run only in Actions.
- Emulator runs are timing-sensitive (fixed 15 s wait; no menu log line in exports yet).
- One gradle run failed to download a plugin; a retry was added.
- Kit test bridges ship inside exports; to be excluded with the slim templates.

## Needs the user
- none now; release signing keys are needed in Phase 7

## Next
- 05-slim-template-build: custom engine templates without unused modules, built in Actions.
