# Seed Garden (seed-garden) — status

Template: merge. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | pending |
| polish | pending |
| verified | pending |
| demo | pending |

## Latest handoff notes

### greybox — phase-5/09b (ab85e28)
- Levels (levels.py --dump 30): beds 2x2 -> 4x4 (21), seed bag 2..8 from 3, stones 1 from
  10 and 2 from 21, slack 0 from 26; best solution 1..7 merges, never drops
- Goals reach stage 5 (flower) at most; start plants are stages 1-3; stages 6-9 only by
  merging past the goal (art still covers 1-9; MAX_LEVEL 9 in rules)
- Before level 3 a freed plot stays empty (no seed bag); undo returns the water drop
- Gates: launch, rules, solvable 300/300, size 0.19 MB; difficulty also passes; stage content
- Next step: content (09c): themed EN/TR, intro lines, garden meta on the menu

### brief — phase-5/09a
- Theme chosen by the user: Seed Garden (plants merge seed -> great tree); art: hand-written SVG
- design/brief.md: 30 levels, seed bag from 3, stones from 10 (2 from 21), no slack from 26,
  garden meta on the menu (a goal plant per won level, a row per 10 levels)
- Review 24/30 (all 4): freed plot before the seed bag (empty); "slack drops" wording;
  stages 8-9 may be unreachable (check the curve in greybox); rewarded only on player tap
- Stage: greybox; next step: greybox (09b)

### scaffold — done
- Has: project/ from template merge, kit 0.9.7 in project/addons/tapowl_kit/
- Next step: brief (design/brief.md)

## Tried and dropped
