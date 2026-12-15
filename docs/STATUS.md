# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-3/07-game-android
**Report counter:** 2 completed steps (interim report at 4; phase report at phase end)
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
| [05-slim-template-build](steps/phase-3/05-slim-template-build.md) | done | 9abe843 |
| [06-slim-template-use](steps/phase-3/06-slim-template-use.md) | done | ab884ba |
| [07-game-android](steps/phase-3/07-game-android.md) | pending | |
| [08-phase-4-plan](steps/phase-3/08-phase-4-plan.md) | pending | |

## Latest handoff notes

### 06-slim-template-use — done (ab884ba..82cc242)
- Has: godot.py (slim_dir, slim_missing, template_env: slim files linked into their own
  XDG_DATA_HOME); export_web/export_android --stock, report "templates"; slim Android exports
  are release builds signed with the debug key; size gate fails over budget from verified
- CI: setup_godot.sh --slim and TAPOWL_REQUIRE_SLIM=1 in ci, web, android
- tide-pools: web download 9.3 → 4.6 MB; APK 53.2 → 23.0 MB; Play download 29.1 → 13.1 MB
- Decision: D-038. Open/issue: kit bridges still ship in exports; the CI emulator often
  hangs on shutdown after a passing test (step limit 10 min, judged by smoke/result.txt)

### 05-slim-template-build — done (9abe843..59c1e44)
- Has: tools/slim/profile.json (flags/modules with reasons), tools/slim/scons_args.py (args,
  profile_hash); .github/workflows/templates.yml (web + android arm64/arm32/x86_64, release
  "slim-<hash>"); setup_godot.sh --slim → <cache>/godot/4.8-stable/slim/<tag>/; test_slim.py
- Pinned: godot-version.json slim_templates (tag slim-138e4e691c). Web wasm gzip 4.6 MB (stock 9.1)
- Next step uses: custom_template paths from setup_godot.sh --slim; android_source.zip for AAB
- Decision: D-037. Open/issue: Android needs vulkan=yes to compile in 4.8; text_server_fb
  has no RTL/complex scripts

### 04-size-budget — done (eddcddc)
- Has: tools/size.py (pck_files, web_report, apk_libs, android_report, size_block,
  budget_warnings, record, markdown); game.json "size" block (manifest SIZE_KEYS); size gate
  warnings; size tables in the android and web job summaries
- tide-pools: web download 9.3 MB, Play download 29.1 MB (max ABI); budgets 8 / 20 MB
- Next step uses: size.py numbers before/after the slim templates; BUDGETS in size.py
- Decision: D-036. Open/issue: kit bridges (ui_dump, runner...) ship in exports: exclude them

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
