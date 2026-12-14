# Report — phase-1 final (2026-12-14)

## Summary
Phase 1 is done: the shared kit (flow, save, UI, feel, audio, i18n, fake monetization)
and the sort template (rules, solver, generator, scenes, vector art) pass all ten gates
on a freshly scaffolded game. Phase 2 takes the first game from idea to web demo.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 09-sort-scenes | tubes from state, undo/restart/hint, stars, SVG art, browser play plan | 924c2a2 |
| 10-gates-ui | input, onboarding, readability gates on a headless UI dump | fe030f6 |
| 11-phase-2-plan | Phase 2 step files, history, this report | 66472da |

## Numbers
- Steps: 11/11 (phase 1 total: kit 6 steps, sort template 3, gates 1, plan 1)
- Tool tests: 84 plus 7 kit test scripts run inside a scaffolded game; CI: green; web: green
- Games: 0 (blank fixture on Pages: https://muskec06.github.io/tapowl/)
- Sort game: 10/10 gates pass; level 1 solved by a scripted browser run in 7 moves
- Export size: web 32 MB (wasm 32 MB, game pack 0.13 MB)

## Decisions taken
- D-023 … D-028: kit autoloads and boot scene, css-px UI scale, KIT_ strings, money only
  via Ads.offer_rewarded/on_level_end, sort difficulty from solver steps, UI gates on a
  headless dump

## Problems and risks
- 32 MB web download; slim export template is planned for Phase 3.
- Default Godot font; a licensed font comes with the Phase 4 asset pipeline.
- The browser play run is local only (not in CI); Phase 2 step 09 runs it on Pages.
- Fixed: steps 08–10 truncated docs/history/phase-1.md; rebuilt from git.

## Needs the user
- Phase 2 step 02: choose the first game's theme and title from proposed options.

## Next
- phase-2/01-brief-rubric, then the first game steps (02–04).
