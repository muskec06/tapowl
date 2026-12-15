# Tide Pools (tide-pools) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | done |
| verified | done |
| demo | done |

## Latest handoff notes

### size — slim templates (82cc242)
- game.json size (2026-12-15, slim): web 15.3 MB, download 4.6 MB gzip (was 9.3); APK 23.0 MB
  (was 53.2); AAB 23.0 MB; Play download arm64-v8a 11.9 MB, armeabi-v7a 13.1 MB (was 29.1)
- Budgets (web 8 MB, Android 20 MB) now enforced by the size gate: pass
- Pages demo serves the slim wasm; web_play --url wins level 1; emulator smoke pass (slim x86_64)
- Run: python3 tools/size.py tide-pools [--android apk/sizes.json aab/sizes.json] --record

### size — measured (eddcddc)
- game.json size (2026-12-15, stock templates): web 31.0 MB, download 9.3 MB gzip; APK 53.2 MB;
  AAB 53.1 MB; Play download arm64-v8a 26.3 MB, armeabi-v7a 29.1 MB
- Budgets (warnings until phase-3/06): web 8 MB, Android 20 MB, both over now
- Pack: 160 KB; test bridges (addons/tapowl_kit/bridge/*) ship in exports (exclude in 05/06)
- Run: python3 tools/size.py tide-pools [--android apk/sizes.json aab/sizes.json] --record

### fix-touch-tap — done (a965378)
- Phone taps on pools counted twice (touch + emulated click), so a selected pool was
  deselected at once and no move happened; level.gd is_tap() fixes it (same in the template)
- level.gd prints "TAPOWL won level N" for web_play; feel re-reviewed 12/13 (design/feel.json)
- Run: python3 tools/web_play.py tide-pools --url https://muskec06.github.io/tapowl/tide-pools/

## Tried and dropped
