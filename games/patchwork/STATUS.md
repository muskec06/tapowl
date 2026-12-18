# Patchwork (patchwork) — status

Template: block. Stage lives in game.json; this file keeps the step notes.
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

### release candidate — phase-7/01
- Chosen by the user (2026-12-18) as the first store release (docs/RELEASE.md)
- Needs the user: Google Play Console and AdMob accounts (none yet, 2026-12-18; steps 04-08)
- Stays at stage demo until its AAB is in a closed test (stage.py release --confirmed-by-user)

### demo — phase-5/08f
- Link: https://muskec06.github.io/tapowl/patchwork/ (site index: block · demo)
- Pages run at 390x844 (web_play --url): level 1 won in 2 moves, no console errors
- Android run 50009482278: APK 23.0 MB, AAB 23.0 MB (Play download 11.9/13.0 MB);
  emulator 1080x2400: started, level 1 won
- Next: release only on the user's decision (stage.py never advances demo -> release)

### verified — phase-5/08e (2bd8949)
- Has: store/listing.json EN/TR (terms match the game), store/screenshots 4x1080x1920 (0.8 MB)
- Export: web 16.1 MB (wasm 15.6 MB slim, pck 0.18 MB)
- Gates 14/14; stage demo
- Next step: demo (08f): Pages demo plays, Android APK/AAB + emulator smoke in CI

## Tried and dropped
