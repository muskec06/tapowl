# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-3/03-aab-build
**Report counter:** 2 completed steps (interim report at 4; phase report at phase end)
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
| [02-emulator-smoke](steps/phase-3/02-emulator-smoke.md) | done | 14130e0 |
| [03-aab-build](steps/phase-3/03-aab-build.md) | pending | |
| [04-size-budget](steps/phase-3/04-size-budget.md) | pending | |
| [05-slim-template-build](steps/phase-3/05-slim-template-build.md) | pending | |
| [06-slim-template-use](steps/phase-3/06-slim-template-use.md) | pending | |
| [07-game-android](steps/phase-3/07-game-android.md) | pending | |
| [08-phase-4-plan](steps/phase-3/08-phase-4-plan.md) | pending | |

## Latest handoff notes

### 02-emulator-smoke — done (14130e0..9c17b0b)
- Has: tools/android_smoke.py (run, screen, phone_dp, to_px, problems, godot_errors);
  android.yml builds x86_64 APKs and runs it on an API 30 AOSP pixel_6 emulator (artifact
  emulator-smoke: shots + logcat); tide-pools: started, level 1 won in 7 moves
- Fixes found: Godot editor stops adb on exit (reconnect after make_plan); fresh emulator
  relaunches the activity and Godot quits (30 s idle, relaunch); SwiftShader shader errors
- Run: python3 tools/android_smoke.py <id> --apk FILE (needs a running emulator)
- Decision: D-034. Open/issue: taps start 15 s after the banner (no menu log line in
  export builds; add one at the next kit change); back button/safe areas: step 07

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

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
