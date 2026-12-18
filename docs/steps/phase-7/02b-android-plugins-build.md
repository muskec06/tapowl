# Phase 7 / 02b — Android ad and billing plugins in the build

**Asks the user first** only if a plugin's license is unclear or not compatible with
AGPL-3.0 distribution (D-007).

**Goal:** The Android build carries pinned ad (Google Mobile Ads with UMP) and Play
Billing plugins, built in CI, while every game still runs the fake providers.

**Tasks**
- Plugins are pinned by 02a (tools/plugins.json, `plugins.py fetch` / `plan`); install
  them into the export copy of the project only, never into games/<id>/.
- export_android.py adds the plugins to the gradle build (AAB and APK) only when a game
  has `release` enabled in game.json; other games build as before.
- Size check: APK/AAB growth is measured by tools/size.py and written in the handoff.
- Emulator smoke still passes with the plugins present and the fake providers active.

**Done when:** android CI green with plugins in the candidate's build; pushed.

**Out of scope:** real providers (03–05), signing (06).
