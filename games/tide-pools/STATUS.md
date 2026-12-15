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

### android — done (b1e7ae2)
- android run 49502550483 (push): slim APK 23.0 MB, AAB 23.0 MB, Play download 11.9/13.1 MB;
  emulator (1080x2400, 420 dpi): starts, level 1 won by taps, back: result -> menu -> quit
- Screens: pools, top bar (Menu, Level 1, ?) and bottom bar (Undo, Restart, Hint) fully
  visible, nothing clipped; no notch on the emulator profile, so cutouts are not covered
- Kit 0.9.3 (Flow.go_back); feel re-reviewed 12/13 (idle_life still false); 13/13 gates pass
- Open/issue: the nightly schedule has not fired yet; idle life (waves static)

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

## Tried and dropped
