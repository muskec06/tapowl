# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-4/01-asset-manifest-gate
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-15-phase-3-final.md
**Completed phases:** 0, 1, 2, 3 (tables in docs/history/phase-0.md … phase-3.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | active |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 4 — Asset pipeline

Step 06 needs the user's decision (external services, cost, license); without it, mark it
"waiting on user" and continue with 07 on the offline providers. Step 07 is a game step.

| Step | Status | Commit |
| --- | --- | --- |
| [01-asset-manifest-gate](steps/phase-4/01-asset-manifest-gate.md) | pending | |
| [02-provider-interface](steps/phase-4/02-provider-interface.md) | pending | |
| [03-audio-pipeline](steps/phase-4/03-audio-pipeline.md) | pending | |
| [04-art-pipeline](steps/phase-4/04-art-pipeline.md) | pending | |
| [05-licensed-font](steps/phase-4/05-licensed-font.md) | pending | |
| [06-external-providers](steps/phase-4/06-external-providers.md) | pending | |
| [07-game-assets](steps/phase-4/07-game-assets.md) | pending | |
| [08-phase-5-plan](steps/phase-4/08-phase-5-plan.md) | pending | |

## Latest handoff notes

### 08-phase-4-plan — done (9905fd7)
- Has: docs/steps/phase-4/01..08 (manifest gate, provider interface, audio, art + export
  filter, licensed font, external providers (user decision), tide-pools assets, phase 5
  plan); Phase 3 table in docs/history/phase-3.md; report docs/reports/2026-12-15-phase-3-final.md
- Next step uses: games/<id>/assets.json (schema 1: path, kind, source, license)
- Open/issue: android nightly cron has not fired yet (only push runs so far)

### 07-game-android — done (b1e7ae2..f72787f)
- Has: kit 0.9.3 flow.gd (back_action, go_back; quit_on_go_back off), android_smoke presses
  back twice (back_problems, smoke/result.txt), tide-pools on kit 0.9.3
- tide-pools Android green in run 49502550483 (push run of the same workflow; the nightly
  cron has not fired yet since android.yml was added: check it in 08)
- Decision: D-039. Open/issue: templates/scaffold games get the back button from the kit;
  kit bridges still ship in exports

### 06-slim-template-use — done (ab884ba..82cc242)
- Has: godot.py (slim_dir, slim_missing, template_env: slim files linked into their own
  XDG_DATA_HOME); export_web/export_android --stock, report "templates"; slim Android exports
  are release builds signed with the debug key; size gate fails over budget from verified
- CI: setup_godot.sh --slim and TAPOWL_REQUIRE_SLIM=1 in ci, web, android
- tide-pools: web download 9.3 → 4.6 MB; APK 53.2 → 23.0 MB; Play download 29.1 → 13.1 MB
- Decision: D-038. Open/issue: kit bridges still ship in exports; the CI emulator often
  hangs on shutdown after a passing test (step limit 10 min, judged by smoke/result.txt)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
