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

### assets — phase-4/07 (4f58380)
- Sounds: tap/pop/success/fail as OGG (synth renders via tools/asset_add.py, 18.5 KB total),
  project/audio/sounds.json; font: kit Nunito (kit 0.9.6); assets gate 20 assets, 20 files
- Idle life: waves and tutorial arrow drift via Feel.drift (off under reduce motion)
- Feel re-reviewed 13/13 (idle_life true); 14/14 gates
- Sizes: web 15.3 MB, download 4.6 MB, pck 175 KB; APK/AAB 23.0 MB, Play 11.9/13.1 MB
- CI run 49566199137: emulator smoke pass (level 1 won); Pages demo updated
- Open/issue: invalid move has shake + haptic but no sound of its own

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

## Tried and dropped
