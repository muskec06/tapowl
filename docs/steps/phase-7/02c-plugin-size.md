# Phase 7 / 02c — Bring the candidate's Android download back under budget

**Goal:** With the ad and billing plugins (02b), patchwork's Play download is
20.6 MB (arm64-v8a) and 21.7 MB (armeabi-v7a), over the 20 MB `android_download`
budget (tools/size.py, D-038); games without plugins download 11.9–13.1 MB.

**Tasks**
- Measure what the plugins add (bundletool sizes, `aapt2`/apkanalyzer dex and native
  breakdown) and write it in the handoff.
- Try R8 shrinking for release gradle builds (the AdMob plugin's
  `enable_r8_optimization` setting, keep rules for Godot and the plugins) in the export
  copy only; the emulator smoke must still pass.
- If the candidate still exceeds 20 MB, propose a separate budget for store candidates
  to the user (it changes D-038) instead of changing it silently.
- Record the candidate's size with `tools/size.py --record` once it fits.

**Done when:** android CI green, emulator smoke passes, the candidate's download is
within budget (or the user approved a new one); pushed.

**Out of scope:** real ad or billing providers (03–05), signing (06).

**Outcome (2026-12-18):** the user found the sizes reasonable and approved a wider
budget: `android_download` is 25 MB (D-055); R8 shrinking was not needed. Patchwork's
size is recorded in game.json (22.8 MB max ABI download).
