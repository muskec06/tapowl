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

### 02-provider-interface — done (1eb2009)
- Has: tools/providers/ (Provider, Result, ProviderError, registry, get; authored_svg.py
  check_svg; synth.py presets, headless WAV render; fake.py with TAPOWL_FAKE_PROVIDER_KEY);
  tools/asset_add.py (add → assets.json entry with sha256); tools/test_providers.py
- Next step uses: synth provider output (WAV, 22050 Hz mono) as the input to OGG conversion;
  asset_add.FOLDERS (audio → project/audio/)
- Run: python3 tools/asset_add.py <id> <provider> <request> [--name N] | --list
- Decision: D-041

### 03-audio-pipeline — done (1b43a40)
- Has: tools/audio.py (convert, check, probe, peak_db; RATE, PEAK_DB, MAX_SECONDS); assets
  gate checks OGG sounds; asset_add converts sound output to OGG; size block "audio";
  kit 0.9.4 audio.gd (_load_source, kit_table fallback, OGG music loop); CI installs ffmpeg
- Kit test plays an OGG headless (tools/test_kit.py writes res://audio/kit_test.ogg)
- Run: python3 tools/audio.py convert SRC DST.ogg [--kind music] | check FILE.ogg
- Decision: D-042. Open/issue: tide-pools still on kit 0.9.3 (syncs in 07); ffmpeg from the
  runner's apt (version printed in CI, not pinned further)

### 04a-art-rules-export-filter — done (b8f3100)
- Has: assets.py image_problems (image_size, import_problems; MAX_RASTER_BYTES/SIDE);
  kit_sync.EXPORT_EXCLUDE + ensure_export_filter (also in export_android preset_text);
  step 04 split into 04a/04b; report docs/reports/2026-12-15-phase-4-interim.md
- tide-pools: kit 0.9.4, presets exclude bridges/tests; pack 168 → 126 KB; web download
  4.6 MB; feel re-reviewed 12/13; 14/14 gates
- Next step uses: authored_svg.check_svg, kit ui palette.json, verify.contrast(fg, bg)
- Decision: D-043
