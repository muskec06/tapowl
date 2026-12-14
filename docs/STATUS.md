# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-3/02-emulator-smoke
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-2-final.md
**Completed phases:** 0, 1, 2 (tables in docs/history/phase-0.md, phase-1.md, phase-2.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | active |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 3 — Android

Step 07 runs as CLAUDE.md "Game step" on tide-pools. Emulator and Android builds run
only in GitHub Actions (D-005).

| Step | Status | Commit |
| --- | --- | --- |
| [01-android-apk](steps/phase-3/01-android-apk.md) | done | b810ea9 |
| [02-emulator-smoke](steps/phase-3/02-emulator-smoke.md) | pending | |
| [03-aab-build](steps/phase-3/03-aab-build.md) | pending | |
| [04-size-budget](steps/phase-3/04-size-budget.md) | pending | |
| [05-slim-template-build](steps/phase-3/05-slim-template-build.md) | pending | |
| [06-slim-template-use](steps/phase-3/06-slim-template-use.md) | pending | |
| [07-game-android](steps/phase-3/07-game-android.md) | pending | |
| [08-phase-4-plan](steps/phase-3/08-phase-4-plan.md) | pending | |

## Latest handoff notes

### 01-android-apk — done (b810ea9)
- Has: tools/export_android.py (export, preset_text, missing, package_name, version_code,
  exportable), android.yml (push/nightly/manual: tests + APKs of verified+ games, artifact
  apk-debug, size table in the job summary), setup_godot.sh --android, godot.run(env=)
- Icons: scaffold project/icon.svg placeholder; tide-pools scallop icon (feel re-reviewed)
- Run: python3 tools/export_android.py tide-pools --abi x86_64 (needs ANDROID_HOME)
- Decision: D-033; tide-pools debug APK 53.2 MB (2 ABIs, stock template)
- Open/issue: no SDK in the session container; the APK test runs only in android.yml

### 10-phase-3-plan — done (09b9f0a)
- Has: docs/steps/phase-3/01..08 (APK, emulator smoke, AAB, size, slim template build/use,
  game Android, phase-4 plan); Phase 2 table and notes in docs/history/phase-2.md
- Report: docs/reports/2026-12-14-phase-2-final.md
- Next step uses: tools/godot-version.json pins (range fetch as web, D-022); android.yml
- Open/issue: release signing needs GitHub Secrets from the user (Phase 7)

### fix-touch-tap — done (a965378)
- Bug (user report): on phones a pool tap did nothing useful; Godot sends a touch and an
  emulated mouse click, the tube handled both and deselected itself. Fix: level.gd is_tap()
  ignores DEVICE_ID_EMULATION clicks (templates/sort and tide-pools)
- web_play taps are touches now; level.gd prints "TAPOWL won level N"; web_play.problems()
  fails a run whose plan has moves but no win (used by web_play, store and feel shots)
- Test: test_sort touch_play_wins_level_1; tide-pools feel re-reviewed 12/13. Decision: D-032
- CI: godot job installs Playwright; kit 0.9.2 runner prints "trace" (state hash) so the
  rules gate no longer passes a randomized game by chance (CI flake). tide-pools keeps kit 0.9.1

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
