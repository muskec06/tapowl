# Phase 3 / 05 — Slim export templates (build)

**Goal:** Custom Godot export templates without unused engine parts, built in Actions.

**Tasks**
- A build profile in the repo (tools/slim/): disable 3D, unused modules and features the
  kit and templates do not use; list them with the reason (one line each).
- .github/workflows/templates.yml (manual, and when the profile or Godot pin changes):
  scons builds web (nothreads, release) and Android (release, arm64 and armv7) templates
  from the pinned Godot tag; cache by profile hash; publish them as a workflow artifact
  or a release asset of this repo (decide; note in DECISIONS).
- Pin the result (sha512) in tools/godot-version.json; setup_godot.sh can fetch it.

**Done when:** the slim templates build in Actions and their sha512 is pinned; pushed.

**Out of scope:** switching the exports to them (06).
