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

### polish — phase-5/08d (7fcd43c)
- Art (authored-svg): prints shape_0..7 (cream on fabric colors + stitch), block, cell,
  hoop (NinePatchRect, edge 22), button (hole cells), linen (tiled, level.gd add_linen)
- Palette: linen bg #efe6d8, terracotta buttons, 8 fabric colors; style.json 4 contrast pairs
- Sounds: tap/pop/success/fail OGG (synth), invalid taps play tap; result unearned stars muted
- Feel review 13/13 (design/feel.json); stage verified; size gate pass (1.2 MB folder)
- Next step: verified (08e): store listing EN/TR + 9:16 screenshots, 14/14 gates

## Tried and dropped
