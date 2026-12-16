# Report — phase-5 interim 2 (2026-12-16)

## Summary
The third template is playable: a merge puzzle (merge equal neighbor tiles to make the
goal tiles within a move limit) has rules, a solver, a generator with a steady curve and
phone scenes, and passes every template gate. The first block game, Patchwork (theme
chosen by the user), has a reviewed brief and is at greybox.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 05-merge-rules-solver | merge rules, IDDFS solver, 6 fixtures | b7d0275 |
| 06-merge-generator | 30 generated levels, solution length 1..7, never drops | a54762d |
| 07-merge-scenes | board, goal tiles, next-tile queue, moves left, EN/TR, web plan | f1a1c32 |
| 08a-block-brief | games/patchwork brief, review 24/30, stage greybox | see STATUS |

## Numbers
- Steps: 8/15 (step 08 split into 08a..08f, one per game stage)
- Tool tests: 171 (all green with Godot, slim templates and ffmpeg; ~10 min locally);
  CI: ci, web, android green (godot job limit raised to 20 min)
- Games: 2 (tide-pools at demo, 14/14; patchwork at greybox); templates built: blank,
  sort, block, merge
- Merge scaffold: level 1 won by touch in the browser; 30 levels generate in ~14 s

## Decisions taken
- D-048 merge variant (equal neighbors, seeded visible queue, goal within a move limit)

## Problems and risks
- The local full test run is ~10 min and grows with each template; the CI godot job
  may need splitting by template before Phase 6.
- Brief review notes for patchwork: define what counts as a move for stars, the undo
  cap is weak next to free take-back, no new rule after level 14.
- ui_dump still lays out level 1 only; late merge levels were checked by screenshot.

## Needs the user
- Phase-4/06: external or paid art/sound providers (still waiting).
- Step 09 (merge game) will start with theme proposals.

## Next
- phase-5/08b-block-greybox, then 08c..08f (content, polish, verified, demo).
