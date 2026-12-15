# Report — phase-4 interim (2026-12-15)

## Summary
The asset pipeline has its checks and its entry path: every asset is listed with license
and checksum and gated, assets come in through small providers, sounds ship as checked
OGG, and exports no longer carry the kit's gate-only code.

## Done since the last report
| Step | Result | Commit |
| --- | --- | --- |
| 01-asset-manifest-gate | tools/assets.py, gate "assets" from stage content | fe2bd3a |
| 02-provider-interface | tools/providers (authored-svg, synth, fake), asset_add.py | 1eb2009 |
| 03-audio-pipeline | tools/audio.py (ffmpeg OGG), kit 0.9.4 OGG playback + fallback | 1b43a40 |
| 04a-art-rules-export-filter | art rules in the gate, export exclude filter | b8f3100 |

## Numbers
- Steps: 4/9 (04 split into 04a/04b)
- Tool tests: 140 (all green with Godot and ffmpeg); CI: ci, web, android green
- Games: 1 (tide-pools at demo, 14/14 gates, kit 0.9.4)
- Sizes: web download 4.6 MB; pack 168 → 126 KB without kit bridges and tests; Play
  download 11.9 / 13.1 MB (last Android measure, before the filter)

## Decisions taken
- D-040 asset gate and license allowlist
- D-041 provider interface, keys only from the environment
- D-042 OGG audio rules and kit fallback
- D-043 art rules, export exclude filter

## Problems and risks
- ffmpeg comes from the runner's apt (8.0 in CI, 6.1 here): outputs differ by version, so
  sound files are made once and committed, never rebuilt in CI.
- The android nightly schedule has still not fired; push runs keep the pipeline proven.
- Idle life remains the one open feel item (planned in 07).

## Needs the user
- Phase 4/06: whether to use an external (maybe paid) asset service; offline until then.

## Next
- 04b-style-sheet: per-game style sheet and palette contrast checks.
