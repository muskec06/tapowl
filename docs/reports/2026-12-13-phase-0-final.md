# Report — phase-0 final (2026-12-13)

## Summary
Phase 0 is done: the pipeline runs headless from scaffold to gates to web export, in the
session container and in Actions. No real game exists yet; Phase 1 builds the kit and the
sort template. The Pages deploy is the only open item and needs a repository setting.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 05-gates-v0 | verify.py: launch, rules, solvable, difficulty, i18n, size; stage map; CI games job | 10a316b |
| 06-web-demo | web export, 390x844 screenshot, Pages workflow, web template by range request | ef413fd, 5aef93c |
| 07-phase-1-plan | 11 Phase 1 step files; STATUS moved to Phase 1 | see STATUS |

## Numbers
- Steps: 7/7
- Tool tests: 57 (Godot-dependent ones run in the CI godot job), CI: green; web: build
  green, deploy failing (see below)
- Games: 0 (blank fixture only, built in temp dirs)
- Export size: web 30.9 MB for the blank fixture (wasm 30.5 MB, pck 9 KB); Android not measured

## Decisions taken
- D-017 … D-022 (Godot 4.8 pin, game.json v1, scaffold layout, rules contract, stage gate
  map, web template by range request)

## Problems and risks
- Pages deploy: deployment is created, then fails within seconds ("try again later");
  site returns 404. Likely the Pages source setting; recheck after the user confirms.
- Web build size (30 MB wasm) is heavy for phones; slim templates are planned in Phase 3.
- Godot exits 0 on runtime script errors; all tools scan the log (D-019).

## Needs the user
- Confirm Settings → Pages → Source = "GitHub Actions" (not "Deploy from a branch").

## Next
- Phase 1, step 01-kit-flow-save.
