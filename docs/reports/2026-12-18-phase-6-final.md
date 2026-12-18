# Report — phase-6 final (2026-12-18)

## Summary
Phase 6 is done: the pipeline runs on its own. Ideas are checked and independently
reviewed before they enter the queue, one command turns an idea into a game, a runbook
tells each run what a stage needs, and two scheduled tasks (daily advance, weekly
scout) run with the user's approval. The first scheduled run pushed a green game step.
Phase 7 (release) is planned in 9 steps; most start with a question to the user.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 09-phase-7-plan | docs/steps/phase-7/01..09, Phase 7 table, this report | 2cb3f78 |

## Numbers
- Steps: 9/9 in phase 6 (07 needed the user to attach the repository to the tasks)
- Tool tests: green (Godot tests skipped locally, run in CI); CI ci, web, android and the
  nightly Android build green
- Games: tide-pools, patchwork, seed-garden at demo; spice-bazaar at content (scheduled);
  ideas in queue: 3

## Decisions taken
- D-050 an idea needs a passing independent review to enter the queue

## Problems and risks
- Scheduled runs use the plan quota every day; cadence can be lowered in task settings.
- Sort levels add no new rule after level 4 (spice-bazaar hook rated 4/5).
- Release needs accounts, keys and legal text the pipeline must never create itself.

## Needs the user
- phase-7/01: the first release candidate and which accounts exist (Play Console, AdMob).
- phase-4/06: license decision for generated art and sound.

## Next
- phase-7/01-release-plan (starts with the questions above).
