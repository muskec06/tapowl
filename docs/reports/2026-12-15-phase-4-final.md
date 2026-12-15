# Report — phase-4 final (2026-12-15)

## Summary
Phase 4 is done except step 06, which waits on the user: assets are listed, licensed
and gated, come in through offline providers, sounds ship as checked OGG, the kit has a
bundled OFL font with a glyph check, and tide-pools uses all of it with a 13/13 feel
review. Phase 5 (block and merge templates) is planned in 10 steps.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 04b-style-sheet | design/style.json, tools/style.py, SVG palette + contrast checks | eee76d5 |
| 05-licensed-font | kit Nunito 700 subset (30 KB), tools/font.py, i18n glyph check | 51ae313 |
| 06-external-providers | waiting on user (external/paid service choice) | — |
| 07-game-assets | tide-pools OGG sfx, idle life via Feel.drift, feel 13/13 | 4f58380 |
| 08-phase-5-plan | docs/steps/phase-5/01..10, Phase 5 table, this report | see STATUS |

## Numbers
- Steps: 8/9 done (04 split into 04a/04b; 06 waiting on user)
- Tool tests: 153 (all green with Godot, slim templates and ffmpeg); CI: ci, web, android green
- Games: 1 (tide-pools at demo, 14/14 gates, kit 0.9.6)
- Sizes: web download 4.6 MB, pack 175 KB (font +25 KB, sfx 18.5 KB); APK/AAB 23.0 MB

## Decisions taken
- D-044 per-game style sheet; SVG colors from it, contrast pairs checked
- D-045 one kit UI font (Nunito, OFL-1.1) subset with pinned fonttools; i18n glyph check

## Problems and risks
- Android nightly schedule not fired yet (push builds green); GDScript colors not style-checked.
- ffmpeg differs between container (6.1) and CI (8.0); sounds are made once and committed.
- Block and merge variants in the Phase 5 plan are the most reasonable reading of D-016
  (fill-the-board polyominoes; merge with a visible seeded queue), not a product decision.

## Needs the user
- Phase-4/06: whether to add external or paid art/sound providers (account, cost, license).
- Optional: confirm or change the block and merge variants before steps 02 and 05.
- Later (08, 09): pick a theme for each new game from the proposals.

## Next
- phase-5/01-template-contract, then the block template (02–04).
