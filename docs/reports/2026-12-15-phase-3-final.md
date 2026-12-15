# Report — phase-3 final (2026-12-15)

## Summary
Android works end to end in GitHub Actions: Tide Pools builds as APK and AAB on slim
engine templates, starts on an emulator, wins level 1 from scripted taps and handles the
back button; web and Android sizes are measured and now within the enforced budgets.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 05-slim-template-build | tools/slim profile, templates.yml, release slim-<hash>, sha512 pinned | 9abe843 |
| 06-slim-template-use | exports on slim templates, budgets enforced from verified | ab884ba |
| 07-game-android | kit 0.9.3 back button, emulator back check, tide-pools green | b1e7ae2 |
| 08-phase-4-plan | docs/steps/phase-4/01..08, Phase 3 history | this push |

## Numbers
- Steps: 8/8
- Tool tests: 123 (all green with Godot); CI: ci, web, android, templates green
- Games: 1 (tide-pools at demo, 13/13 gates)
- Sizes (slim): web download 4.6 MB (was 9.3); APK 23.0 MB (was 53.2); Play download
  11.9 MB arm64-v8a / 13.1 MB armeabi-v7a (was 29.1); budgets 8 MB web, 20 MB Android

## Decisions taken
- D-037 slim release templates from tools/slim, published as GitHub release slim-<hash>
- D-038 exports use the slim templates (stock as fallback); budgets fail from verified
- D-039 Android back button in kit Flow; emulator smoke presses it

## Problems and risks
- The android nightly schedule has not fired yet; only push runs prove the pipeline.
- The CI emulator often hangs on shutdown after a passing test; the step is cut at
  10 minutes and judged by smoke/result.txt.
- Godot 4.8 Android needs vulkan=yes to compile; text_server_fb has no RTL/complex
  scripts (fine for EN/TR, revisit before such locales).
- Kit test bridges still ship in exports (planned in phase-4/04); idle life is the one
  open feel item (phase-4/07).

## Needs the user
- Phase 4 step 06: whether to use any external (possibly paid) asset service; until then
  the pipeline uses offline providers only. Release signing keys stay a Phase 7 item.

## Next
- Phase 4 — asset pipeline, starting with 01-asset-manifest-gate.
