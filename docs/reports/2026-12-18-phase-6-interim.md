# Report — phase-6 interim (2026-12-18)

## Summary
The idea queue is now safe for unattended runs: idea files are format-checked, enter
the queue only with a passing independent review, and become a game folder with one
command. A stage runbook tells a fresh session what each game step does.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-idea-check | tools/ideas.py check, registry next skips failing ideas, CI step | c774465 |
| 02-idea-review | docs/idea-rubric.md, ideas.py review record, hash-bound Review line | 6d5f034 |
| 03-idea-to-game | ideas.py start idea:<file> (newgame, design/idea.md, D-016 limit) | 8b3fd1d |
| 04-stage-runbook | docs/GAME_STEPS.md, stage.py todo, advance prompt updated | f6bfbcb |

## Numbers
- Steps: 4/9 in phase 6
- Tool tests: green without Godot (heavy tests skipped locally); CI ci, web, android green
- Games: 3 at demo (tide-pools, patchwork, seed-garden); ideas in queue: 0

## Decisions taken
- D-050 an idea needs a passing independent review to enter the queue

## Problems and risks
- The queue is empty until the scout dry run (05); the advance task would print "none".
- The rubrics are only as good as the reviewer agent; 05 and 06 test them for real.

## Needs the user
- phase-6/07: approval for scheduled tasks (plan quota, unattended pushes to main).
- phase-4/06 still waits (license of generated assets).

## Next
- phase-6/05-scout-dry-run, then 06-advance-dry-run.
