# Phase 4 — history

## Older handoff notes

### 01-asset-manifest-gate — done (fe2bd3a)
- Has: tools/assets.py (check, fix_checksums, gate, asset_files; KINDS, LICENSES); gate
  "assets" in verify.py (from stage content) and manifest.GATES; newgame writes checksums
- tide-pools: 20 assets (16 files) with sha256, gate pass (14/14)
- Next step uses: assets.fix_checksums(game_dir), assets.KINDS/LICENSES for provider output
- Run: python3 tools/assets.py <id> [--fix-checksums] | --all
- Decision: D-040. Open/issue: kit files (addons/) are not scanned; the kit font (05) needs
  its own license record
