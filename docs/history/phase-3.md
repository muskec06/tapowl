# Phase 3 — history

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
