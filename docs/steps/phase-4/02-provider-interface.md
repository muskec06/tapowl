# Phase 4 / 02 — Asset provider interface

**Goal:** One small interface turns an asset request into a file plus its assets.json
entry, whatever produces it.

**Tasks**
- tools/providers/: base `Provider` (name, kinds, `available()`, `make(request, out)` →
  file path + source/license text); a registry; keys only from the environment or
  GitHub Secrets (D-006), never from files in the repo.
- Built-in offline providers: `authored-svg` (Claude-authored SVG, checked by the gate)
  and `synth` (kit synth sounds rendered to a WAV/OGG file by a headless Godot script).
- tools/asset_add.py `<id> <provider> <request>`: runs a provider, writes the file under
  project/, adds the assets.json entry with checksum (01's tool).
- A fake provider for tests; a missing key reports "not available", never fails a build.

**Done when:** asset_add.py adds an authored SVG and a rendered synth sound to a fixture
game and the assets gate passes; pushed.

**Out of scope:** any paid or external provider (needs the user's decision, step 06).
