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
