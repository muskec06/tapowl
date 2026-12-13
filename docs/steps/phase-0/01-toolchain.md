# Phase 0 / 01 — Toolchain

**Goal:** Godot runs headless in the session container and in Actions, at a pinned version.

**Tasks**
- Pick the latest stable Godot 4.x release; record version and download checksums in
  `tools/godot-version.json` and a D-015 note in the handoff.
- `tools/setup_godot.sh`: downloads the pinned Linux editor binary (and, behind a flag,
  the export templates) from GitHub releases into a cache directory outside the repo;
  idempotent and quiet.
- `tools/godot.py`: thin wrapper that runs Godot headless with a timeout, writes the
  full log to a file and prints only errors and the last lines.
- Smoke project under `tools/fixtures/smoke/`: a minimal project whose script prints a
  line and exits; test that it runs headless.
- CI: add a "godot" job that runs setup (cached) and the smoke test.

**Done when:** tool tests and the smoke test are green locally and in Actions; pushed.

**Out of scope:** export templates in CI, web or Android export, manifests, kit.
