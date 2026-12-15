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

### demo — done (0697917)
- Link: https://muskec06.github.io/tapowl/tide-pools/ (site index lists it as sort · demo)
- Pages run at 390x844 (web_play --url): level 1 solved in 7 moves, 3 stars, no console errors
- Export: web 32.5 MB (wasm 32.0 MB, pck 0.15 MB); store screenshots 0.3 MB
- Next: release only on the user's decision (stage.py never advances demo → release)
- Open/issue: hook/meta reward (beach collection) from the brief review; idle life not seen
  by the feel reviewer; kit_sync uid churn; wasm size is the engine (Phase 3 size work)

## Tried and dropped
