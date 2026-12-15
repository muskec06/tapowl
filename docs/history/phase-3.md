# Phase 3 — history

## Phase 3 table

Step 07 runs as CLAUDE.md "Game step" on tide-pools. Emulator and Android builds run
only in GitHub Actions (D-005).

| Step | Status | Commit |
| --- | --- | --- |
| [01-android-apk](../steps/phase-3/01-android-apk.md) | done | b810ea9 |
| [02-emulator-smoke](../steps/phase-3/02-emulator-smoke.md) | done | 14130e0 |
| [03-aab-build](../steps/phase-3/03-aab-build.md) | done | 2c1757a |
| [04-size-budget](../steps/phase-3/04-size-budget.md) | done | eddcddc |
| [05-slim-template-build](../steps/phase-3/05-slim-template-build.md) | done | 9abe843 |
| [06-slim-template-use](../steps/phase-3/06-slim-template-use.md) | done | ab884ba |
| [07-game-android](../steps/phase-3/07-game-android.md) | done | b1e7ae2 |
| [08-phase-4-plan](../steps/phase-3/08-phase-4-plan.md) | done | 9905fd7 |

## Older handoff notes

### 01-android-apk — done (b810ea9)
- Has: tools/export_android.py (export, preset_text, missing, package_name, version_code,
  exportable), android.yml (push/nightly/manual: tests + APKs of verified+ games, artifact
  apk-debug, size table in the job summary), setup_godot.sh --android, godot.run(env=)
- Icons: scaffold project/icon.svg placeholder; tide-pools scallop icon (feel re-reviewed)
- Run: python3 tools/export_android.py tide-pools --abi x86_64 (needs ANDROID_HOME)
- Decision: D-033; tide-pools debug APK 53.2 MB (2 ABIs, stock template)
- Open/issue: no SDK in the session container; the APK test runs only in android.yml

### 02-emulator-smoke — done (14130e0..550074a)
- Has: tools/android_smoke.py (run, screen, phone_dp, to_px, problems, godot_errors);
  android.yml builds x86_64 APKs and runs it on an API 30 AOSP pixel_6 emulator (artifact
  emulator-smoke: shots + logcat); tide-pools: started, level 1 won in 7 moves
- Fixes: reconnect adb after Godot (it stops adb on exit); 30 s idle + relaunch on a fresh
  emulator; 15 s after the banner before taps; AOSP image (Google APIs one too slow)
- Run: python3 tools/android_smoke.py <id> --apk FILE (needs a running emulator)
- Decision: D-034. Open/issue: no menu log line in exports (fixed wait); back button (07)

### 03-aab-build — done (2c1757a..51db2c6)
- Has: export_android.py --aab (bundletool, bundle_sizes, parse_sizes; android_source.zip,
  build-tools 36.1.0, android-36, bundletool 1.18.3 pinned); android.yml uploads aab-debug,
  AAB size table in the job summary, export logs on failure
- tide-pools AAB 53.1 MB; Play download arm64-v8a 26.3 MB, armeabi-v7a 29.1 MB
- Run: python3 tools/export_android.py tide-pools --aab (needs ANDROID_HOME, network)
- Decision: D-035. Open/issue: one gradle run failed to download the Kotlin plugin (retry
  added); release signing waits for Phase 7

### 04-size-budget — done (eddcddc)
- Has: tools/size.py (pck_files, web_report, apk_libs, android_report, size_block,
  budget_warnings, record, markdown); game.json "size" block (manifest SIZE_KEYS); size gate
  warnings; size tables in the android and web job summaries
- tide-pools: web download 9.3 MB, Play download 29.1 MB (max ABI); budgets 8 / 20 MB
- Next step uses: size.py numbers before/after the slim templates; BUDGETS in size.py
- Decision: D-036. Open/issue: kit bridges (ui_dump, runner...) ship in exports: exclude them

### 05-slim-template-build — done (9abe843..59c1e44)
- Has: tools/slim/profile.json (flags/modules with reasons), tools/slim/scons_args.py (args,
  profile_hash); .github/workflows/templates.yml (web + android arm64/arm32/x86_64, release
  "slim-<hash>"); setup_godot.sh --slim → <cache>/godot/4.8-stable/slim/<tag>/; test_slim.py
- Pinned: godot-version.json slim_templates (tag slim-138e4e691c). Web wasm gzip 4.6 MB (stock 9.1)
- Next step uses: custom_template paths from setup_godot.sh --slim; android_source.zip for AAB
- Decision: D-037. Open/issue: Android needs vulkan=yes to compile in 4.8; text_server_fb
  has no RTL/complex scripts

### 06-slim-template-use — done (ab884ba..82cc242)
- Has: godot.py (slim_dir, slim_missing, template_env: slim files linked into their own
  XDG_DATA_HOME); export_web/export_android --stock, report "templates"; slim Android exports
  are release builds signed with the debug key; size gate fails over budget from verified
- CI: setup_godot.sh --slim and TAPOWL_REQUIRE_SLIM=1 in ci, web, android
- tide-pools: web download 9.3 → 4.6 MB; APK 53.2 → 23.0 MB; Play download 29.1 → 13.1 MB
- Decision: D-038. Open/issue: kit bridges still ship in exports; the CI emulator often
  hangs on shutdown after a passing test (step limit 10 min, judged by smoke/result.txt)

### 07-game-android — done (b1e7ae2..f72787f)
- Has: kit 0.9.3 flow.gd (back_action, go_back; quit_on_go_back off), android_smoke presses
  back twice (back_problems, smoke/result.txt), tide-pools on kit 0.9.3
- tide-pools Android green in run 49502550483 (push run of the same workflow; the nightly
  cron has not fired yet since android.yml was added: check it in 08)
- Decision: D-039. Open/issue: templates/scaffold games get the back button from the kit;
  kit bridges still ship in exports

### 08-phase-4-plan — done (9905fd7)
- Has: docs/steps/phase-4/01..08 (manifest gate, provider interface, audio, art + export
  filter, licensed font, external providers (user decision), tide-pools assets, phase 5
  plan); Phase 3 table in docs/history/phase-3.md; report docs/reports/2026-12-15-phase-3-final.md
- Next step uses: games/<id>/assets.json (schema 1: path, kind, source, license)
- Open/issue: android nightly cron has not fired yet (only push runs so far)
