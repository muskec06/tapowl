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
| demo | pending |

## Latest handoff notes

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

### content — phase-5/08c (809980e)
- Text: EN/TR themed (squares, patches, sewing), TR title "Yamalı Yorgan"; intro lines
  TUTORIAL (1), TURN_INTRO (11), BUTTONS_INTRO (14) via level.gd intro_key()
- Menu: quilt of 10 squares (won levels sewn, block.svg + symbol in item colors),
  "Quilt n: k of 10", "Finished quilts: n" (menu.gd sewn_squares, finished_quilts)
- Gates: content set pass (difficulty 40 levels, i18n 52 texts fit, monetization, assets);
  input/readability/onboarding also pass; stage polish
- Next step: polish (08d): fabric prints, hoop/linen art, palette, style.json, OGG, feel

## Tried and dropped
