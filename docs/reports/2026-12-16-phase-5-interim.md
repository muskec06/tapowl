# Report — phase-5 interim (2026-12-16)

## Summary
The second template is playable: a block puzzle ("fill the board with the pieces") has
rules, a solver, a level generator with a difficulty curve and phone scenes, and passes
every template gate. Templates now follow one written contract checked by tests.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-template-contract | templates/README.md contract, tools/test_templates.py | 18bc766 |
| 02-block-rules-solver | block rules, shapes, backtracking solver, 6 fixtures | 785e95c |
| 03-block-generator | 30 generated levels, pieces 2..8, effort rises per row | e4d586c |
| 04-block-scenes | board + tray scenes, Turn button, art, EN/TR, web plan | c58717e |

## Numbers
- Steps: 4/10
- Tool tests: 165 (all green with Godot, slim templates and ffmpeg; ~6.5 min locally);
  CI: ci, web, android green
- Games: 1 (tide-pools at demo, 14/14 gates); templates built: blank, sort, block
- Block scaffold: 0.20 MB pack, level 1 won by touch in the browser

## Decisions taken
- D-046 template contract and shared template tests
- D-047 block = fill the board with polyominoes (the user asked Claude to decide)

## Problems and risks
- The ui_dump gates lay out level 1 only; rotation levels (Turn button) were checked by
  a manual screenshot. A per-template "layout levels" list would cover them.
- The random bot wins the tiny early block boards (random_max_win 1.0, as in sort).
- The local full test run nears 7 minutes; CI splits it into jobs.

## Needs the user
- Phase-4/06: external or paid art/sound providers (still waiting).
- Optional: confirm the merge variant before step 05 (equal tiles merge, seeded visible
  queue, goal within a move limit).

## Next
- phase-5/05-merge-rules-solver, then the merge generator and scenes (06–07).
