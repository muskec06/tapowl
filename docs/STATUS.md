# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-4/04a-art-rules-export-filter
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-15-phase-3-final.md
**Completed phases:** 0, 1, 2, 3 (tables in docs/history/phase-0.md … phase-3.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | active |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 4 — Asset pipeline

Step 06 needs the user's decision (external services, cost, license); without it, mark it
"waiting on user" and continue with 07 on the offline providers. Step 07 is a game step.

| Step | Status | Commit |
| --- | --- | --- |
| [01-asset-manifest-gate](steps/phase-4/01-asset-manifest-gate.md) | done | fe2bd3a |
| [02-provider-interface](steps/phase-4/02-provider-interface.md) | done | 1eb2009 |
| [03-audio-pipeline](steps/phase-4/03-audio-pipeline.md) | done | 1b43a40 |
| [04a-art-rules-export-filter](steps/phase-4/04a-art-rules-export-filter.md) | pending | |
| [04b-style-sheet](steps/phase-4/04b-style-sheet.md) | pending | |
| [05-licensed-font](steps/phase-4/05-licensed-font.md) | pending | |
| [06-external-providers](steps/phase-4/06-external-providers.md) | pending | |
| [07-game-assets](steps/phase-4/07-game-assets.md) | pending | |
| [08-phase-5-plan](steps/phase-4/08-phase-5-plan.md) | pending | |

## Latest handoff notes

### 03-audio-pipeline — done (1b43a40)
- Has: tools/audio.py (convert, check, probe, peak_db; RATE, PEAK_DB, MAX_SECONDS); assets
  gate checks OGG sounds; asset_add converts sound output to OGG; size block "audio";
  kit 0.9.4 audio.gd (_load_source, kit_table fallback, OGG music loop); CI installs ffmpeg
- Kit test plays an OGG headless (tools/test_kit.py writes res://audio/kit_test.ogg)
- Run: python3 tools/audio.py convert SRC DST.ogg [--kind music] | check FILE.ogg
- Decision: D-042. Open/issue: tide-pools still on kit 0.9.3 (syncs in 07); ffmpeg from the
  runner's apt (version printed in CI, not pinned further)

### 02-provider-interface — done (1eb2009)
- Has: tools/providers/ (Provider, Result, ProviderError, registry, get; authored_svg.py
  check_svg; synth.py presets, headless WAV render; fake.py with TAPOWL_FAKE_PROVIDER_KEY);
  tools/asset_add.py (add → assets.json entry with sha256); tools/test_providers.py
- Next step uses: synth provider output (WAV, 22050 Hz mono) as the input to OGG conversion;
  asset_add.FOLDERS (audio → project/audio/)
- Run: python3 tools/asset_add.py <id> <provider> <request> [--name N] | --list
- Decision: D-041

### 01-asset-manifest-gate — done (fe2bd3a)
- Has: tools/assets.py (check, fix_checksums, gate, asset_files; KINDS, LICENSES); gate
  "assets" in verify.py (from stage content) and manifest.GATES; newgame writes checksums
- tide-pools: 20 assets (16 files) with sha256, gate pass (14/14)
- Next step uses: assets.fix_checksums(game_dir), assets.KINDS/LICENSES for provider output
- Run: python3 tools/assets.py <id> [--fix-checksums] | --all
- Decision: D-040. Open/issue: kit files (addons/) are not scanned; the kit font (05) needs
  its own license record

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
