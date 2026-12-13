# Report — phase-0 interim (2026-12-13)

## Summary
The foundation runs end to end without a display: Godot 4.8 is pinned and runs headless
locally and in Actions, one command scaffolds a game that opens in Godot, and bots play
any game's rules and report one JSON line. No game is in the repo yet (by design).

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-toolchain | Godot 4.8-stable pinned, headless wrapper, smoke test, CI job | 74a43a6 |
| 02-manifest-registry | game.json v1 validator, REGISTRY.md, `next`, `changed` | ed504a9 |
| 03-scaffold | newgame tool, blank template, kit vendoring and sync | 1f6324a |
| 04-rules-bot-harness | rules contract, runner, 3 bots, playtest tool | see STATUS |

## Numbers
- Steps: 4/7
- Tool tests: 38 (3 need Godot and run in the CI godot job), CI: green
- Games: 0
- Export size: not measured (web export is step 06)

## Decisions taken
- D-017 Godot pinned to 4.8-stable, sha512-verified download
- D-018 game.json v1; step state and gate results in the manifest
- D-019 scaffold layout, .po translations; gates read the log, not the exit code
- D-020 rules contract over plain dictionaries; timeout counts as no win

## Problems and risks
- Godot exits 0 on runtime script errors; every gate must scan the log (D-019).
- Export presets are parsed but no export ran yet; templates arrive in step 06.

## Needs the user
- none

## Next
- 05-gates-v0, then 06-web-demo and the Phase 1 plan.
