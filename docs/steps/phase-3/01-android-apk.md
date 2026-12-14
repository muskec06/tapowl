# Phase 3 / 01 — Android APK in Actions

**Goal:** Every game at stage verified or later builds a debug APK in GitHub Actions.

**Tasks**
- Pin the Android pieces in tools/godot-version.json: android_debug.apk and
  android_release.apk taken from the export templates archive by range request (as the
  web templates, D-022), Java and Android SDK/build-tools versions.
- tools/export_android.py `<id> [--out DIR]`: write the Android export preset (package
  name from the game id, portrait, arm64-v8a and armeabi-v7a, min SDK from the pin),
  export a debug APK outside the repo, report its size; clear error when the SDK, Java
  or template is missing.
- Debug signing only: the debug keystore is generated in the job (keytool), never
  committed (D-006).
- .github/workflows/android.yml: on push to main (paths: games, kit, templates, tools),
  nightly and manual; builds every game at verified+ and uploads the APKs as artifacts.
- Tests: preset text and package name; the export runs where an SDK exists, else skips
  (REQUIRED only in the Android job).

**Done when:** android.yml builds tide-pools' APK green and the artifact is listed; pushed.

**Out of scope:** emulator (02), AAB (03), release signing (Phase 7, needs GitHub Secrets).
