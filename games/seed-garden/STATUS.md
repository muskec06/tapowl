# Seed Garden (seed-garden) — status

Template: merge. Stage lives in game.json; this file keeps the step notes.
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

### demo — phase-5/09f (d4a2020)
- Pages demo https://muskec06.github.io/tapowl/seed-garden/ : web_play --url won level 1
- Android CI (d4a2020): APK 23.0 MB, AAB 23.0 MB, emulator smoke level 1 won
- No code change; game complete for phase 5 (stage demo)

### verified — phase-5/09e (1624a3a)
- store/listing.json EN/TR (TR title "Tohum Bahçesi"): 30 levels, garden rows, seed bag,
  stones, dry levels; 3 undos, rewarded hint/undo, ads from level 5, remove-ads purchase
- store/screenshots: 4 JPEG 9:16 (menu, level start, level mid, result), 0.33 MB
- Gates: 14/14 pass; stage demo
- Open: shot 03 shows level 1 already won (one-merge level, win dim fading in)
- Next step: demo (09f): Pages demo + Android CI build

### polish — phase-5/09d (fa88de4)
- Art (authored-svg): plants shape_0..8 (stage 1..9), cell (soil plot), frame (NinePatchRect,
  edge 20), stone (blocked plots), grass (tiled, level.gd add_grass on every screen)
- Tile: stage color panel, plant fills it, number badge top left (body/small)
- Palette: lawn #2f4a2c, sun-yellow buttons, 9 light stage colors; style.json 5 contrast pairs
- Sounds tap/pop/success/fail (OGG); merge leaf burst, goal chime, wrong tap sound
- Feel 13/13; stage verified. Next step: verified (09e): store listing + screenshots
