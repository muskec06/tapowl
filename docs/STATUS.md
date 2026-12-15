# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-3/05-slim-template-build
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-15-phase-3-interim.md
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
| [03-aab-build](steps/phase-3/03-aab-build.md) | done | 2c1757a |
| [04-size-budget](steps/phase-3/04-size-budget.md) | done | eddcddc |
| [05-slim-template-build](steps/phase-3/05-slim-template-build.md) | pending | |
| [06-slim-template-use](steps/phase-3/06-slim-template-use.md) | pending | |
| [07-game-android](steps/phase-3/07-game-android.md) | pending | |
| [08-phase-4-plan](steps/phase-3/08-phase-4-plan.md) | pending | |

## Latest handoff notes

### 04-size-budget — done (eddcddc)
- Has: tools/size.py (pck_files, web_report, apk_libs, android_report, size_block,
  budget_warnings, record, markdown); game.json "size" block (manifest SIZE_KEYS); size gate
  warnings; size tables in the android and web job summaries
- tide-pools: web download 9.3 MB, Play download 29.1 MB (max ABI); budgets 8 / 20 MB
- Next step uses: size.py numbers before/after the slim templates; BUDGETS in size.py
- Decision: D-036. Open/issue: kit bridges (ui_dump, runner...) ship in exports: exclude them

### 03-aab-build — done (2c1757a..51db2c6)
- Has: export_android.py --aab (bundletool, bundle_sizes, parse_sizes; android_source.zip,
  build-tools 36.1.0, android-36, bundletool 1.18.3 pinned); android.yml uploads aab-debug,
  AAB size table in the job summary, export logs on failure
- tide-pools AAB 53.1 MB; Play download arm64-v8a 26.3 MB, armeabi-v7a 29.1 MB
- Run: python3 tools/export_android.py tide-pools --aab (needs ANDROID_HOME, network)
- Decision: D-035. Open/issue: one gradle run failed to download the Kotlin plugin (retry
  added); release signing waits for Phase 7

### 02-emulator-smoke — done (14130e0..550074a)
- Has: tools/android_smoke.py (run, screen, phone_dp, to_px, problems, godot_errors);
  android.yml builds x86_64 APKs and runs it on an API 30 AOSP pixel_6 emulator (artifact
  emulator-smoke: shots + logcat); tide-pools: started, level 1 won in 7 moves
- Fixes: reconnect adb after Godot (it stops adb on exit); 30 s idle + relaunch on a fresh
  emulator; 15 s after the banner before taps; AOSP image (Google APIs one too slow)
- Run: python3 tools/android_smoke.py <id> --apk FILE (needs a running emulator)
- Decision: D-034. Open/issue: no menu log line in exports (fixed wait); back button (07)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
