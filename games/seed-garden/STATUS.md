# Seed Garden (seed-garden) — status

Template: merge. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | done |
| verified | pending |
| demo | pending |

## Latest handoff notes

### polish — phase-5/09d (fa88de4)
- Art (authored-svg): plants shape_0..8 (stage 1..9), cell (soil plot), frame (NinePatchRect,
  edge 20), stone (blocked plots), grass (tiled, level.gd add_grass on every screen)
- Tile: stage color panel, plant fills it, number badge top left (body/small)
- Palette: lawn #2f4a2c, sun-yellow buttons, 9 light stage colors; style.json 5 contrast pairs
- Sounds tap/pop/success/fail (OGG); merge leaf burst, goal chime, wrong tap sound
- Feel 13/13; stage verified. Next step: verified (09e): store listing + screenshots

### content — phase-5/09c (6a974bd)
- Text: EN/TR themed (plants, water, seed bag), TR title "Tohum Bahçesi"; intro lines
  TUTORIAL (1), BAG_INTRO (3), STONES_INTRO (10), TIGHT_INTRO (26) via level.gd intro_key()
- Menu: garden row of 10 plots, a won level shows its goal plant (rules/garden.gd
  GOAL_STAGES, checked against the generator in tests/test_rules.gd); "Rows in bloom: n"
- level.gd: static make_tile/paint/load_colors shared with the menu
- Gates: content set pass; input/readability/onboarding also pass; stage polish
- Next step: polish (09d): plant art 1-9, soil/frame/stone art, palette, OGG, feel review

### greybox — phase-5/09b (ab85e28)
- Levels (levels.py --dump 30): beds 2x2 -> 4x4 (21), seed bag 2..8 from 3, stones 1 from
  10 and 2 from 21, slack 0 from 26; best solution 1..7 merges, never drops
- Goals reach stage 5 (flower) at most; start plants are stages 1-3; stages 6-9 only by
  merging past the goal (art still covers 1-9; MAX_LEVEL 9 in rules)
- Before level 3 a freed plot stays empty (no seed bag); undo returns the water drop
- Gates: launch, rules, solvable 300/300, size 0.19 MB; difficulty also passes; stage content
- Next step: content (09c): themed EN/TR, intro lines, garden meta on the menu

## Tried and dropped
