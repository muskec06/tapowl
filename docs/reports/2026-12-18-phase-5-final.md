# Report — phase-5 final (2026-12-18)

## Summary
Phase 5 is done: the block and merge templates follow one tested template contract, and
one game from each (Patchwork, Seed Garden) went from brief to a Pages demo and green
Android CI. Three templates now exist, so scheduled new-game creation may start (D-016).
Phase 6 (automation) is planned in 9 steps.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 09d-merge-polish | plant art 1-9, soil/frame/stone/grass, OGG sounds, feel 13/13 | fa88de4 |
| 09e-merge-verified | store listing EN/TR, 4 screenshots, 14/14 gates, stage demo | 1624a3a |
| 09f-merge-demo | Pages demo won by web_play; APK/AAB and emulator green | d4a2020 |
| 10-phase-6-plan | docs/steps/phase-6/01..09, Phase 6 table, this report | (this push) |

## Numbers
- Steps: 20/20 in phase 5 (08 and 09 split into a..f, one stage per session)
- Tool tests: 171 green with Godot, slim templates and ffmpeg; CI ci, web, android green
- Games: 3 at demo with 14/14 gates (tide-pools sort, patchwork block, seed-garden merge)
- Sizes: APK/AAB 23.0 MB each; seed-garden folder 1.2 MB, store shots 0.33 MB

## Decisions taken
- D-046 template contract + tools/test_templates.py; D-047 block = fill the board;
  D-048 merge = equal neighbors merge with a visible queue; D-049 CI checks passed gates

## Problems and risks
- phase-4/06 (external/paid art and sound providers) still waits on the user.
- Merge goals reach stage 5 only; patchwork levels 28-40 share one difficulty.
- Store shot "level mid" shows a won level when level 1 needs one move (cosmetic).
- CI godot job takes ~13 of its 20 minutes; more games will need a split or caching.

## Needs the user
- phase-4/06: use the Google API key for generated art/sound (license of generated assets).
- phase-6/07: approval for scheduled tasks (plan quota, unattended pushes to main).

## Next
- phase-6/01-idea-check, then the idea review, idea-to-game and the stage runbook.
