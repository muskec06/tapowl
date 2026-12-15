# Phase 4 / 01 — Asset manifest checks

**Goal:** Every committed asset is listed with source, license and checksum, and a gate
fails when one is not (D-009).

**Tasks**
- tools/assets.py: validate games/<id>/assets.json (schema, kinds image/sfx/music/font,
  path exists or is a `synth:` entry, license in an allowlist compatible with AGPL-3.0,
  source text, sha256 checksum of the file); `--fix-checksums` writes missing checksums.
- Unlisted files under project/ art, audio and font folders (by extension) fail; listed
  files that are gone fail.
- New gate "assets" in verify.py (required from stage content); scaffold writes a valid
  assets.json; tide-pools passes (checksums recorded through the tool).
- Tests in tools/test_assets.py.

**Done when:** the assets gate runs in CI for changed games and tide-pools passes; pushed.

**Out of scope:** providers and new assets (02–05).
