# Phase 7 / 02a — Pin the Android ad and billing plugins

**Asks the user first** only if a plugin's license is unclear or not compatible with
AGPL-3.0 distribution (D-007).

**Goal:** Maintained Godot 4 Android plugins for Google Mobile Ads (with UMP consent)
and Google Play Billing are chosen, pinned and verifiable, without touching any build.

**Tasks**
- Record name, version, license, source, release URL, size and sha512 of every file in
  tools/plugins.json (D-015); an install rule maps archive entries to `addons/`.
- tools/plugins.py: `check` (offline: pins well formed, license allowed), `fetch`
  (download to $TAPOWL_CACHE/plugins, verify sha512), `plan` (entries -> paths).
- CI: `check` in the ci job; `fetch` in the android job. Never commit binaries.

**Done when:** tool tests and CI green; pushed.

**Out of scope:** gradle wiring, game.json `release` flag, size check, emulator (02b).
