# Phase 3 / 03 — AAB build

**Goal:** Actions also builds an Android App Bundle (the format Play needs), debug-signed.

**Tasks**
- Gradle build: install the Godot Android build template into a copy of the project in
  the job (never commit android/ build files), pin the Gradle/AGP versions it needs.
- tools/export_android.py `--aab`: export the AAB; bundletool (pinned) builds a universal
  APK set from it to check it opens and to read per-device download sizes.
- android.yml uploads the AAB next to the APK.

**Done when:** tide-pools AAB builds in Actions and bundletool reports its sizes; pushed.

**Out of scope:** upload signing key and Play Console (Phase 7, user accounts).
