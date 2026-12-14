# Report — phase-1 interim 2 (2026-12-14)

## Summary
The kit is complete for Phase 1: i18n with a layout check and monetization behind fake
providers. The sort template has rules, a solver and a generator; 30 generated levels pass
every gate with difficulty rising level by level. Next are the sort scenes.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 05-kit-i18n | I18n autoload, KIT_ keys, settings screen, placeholder and 390x844 layout gate | 30294f4 |
| 06-kit-monetization | Ads/Iap/Analytics/Consent with fakes, monetization gate with ad replay | e8dab89 |
| 07-sort-rules-solver | sort rules (undo, locked, hidden), weighted A* solver, hint = solver | e9c7dd6 |
| 08-sort-generator | seeded level generator with step bands, tools/levels.py dump | facd391 |

## Numbers
- Steps: 8/11
- Tool tests: 75 plus 7 kit test scripts run inside a scaffolded game; CI: green; web: green
- Games: 0 (blank fixture on Pages: https://muskec06.github.io/tapowl/)
- Sort levels 1–30: 3→7 colors, solution 7→25 moves; full gate run about 35 s
- Export size: web 32 MB (unchanged)

## Decisions taken
- D-025 KIT_ string keys and kit fallback screens; layout checked headless per locale
- D-026 game code reaches money only via Ads.offer_rewarded / Ads.on_level_end
- D-027 sort layout depends on level only; difficulty = solver steps in a rising band

## Problems and risks
- Random play almost never loses a sort level, so random_max_win is 1.0 for sort; the
  difficulty signal is greedy (solver) steps.
- The solver is weighted A*: hints are short but not always the shortest path.
- Default Godot font and placeholder art until Phase 4.

## Needs the user
- none

## Next
- 09-sort-scenes, 10-gates-ui, 11-phase-2-plan
