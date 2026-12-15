# Phase 4 / 03 — Audio pipeline (short OGG)

**Goal:** Games can ship short OGG sound effects and an optional music loop that the kit
plays, within the size budget.

**Tasks**
- Convert/normalize tool (ffmpeg or oggenc from apt in Actions; pin versions): mono,
  44.1 kHz, peak/loudness normalized, max length per kind (sfx ≤ 2 s, music loop ≤ 60 s),
  trimmed silence; checks run in the assets gate.
- Kit Audio: play `res://` OGG sounds by name from a per-game sound map, falling back to
  synth sounds; volume/mute settings unchanged. Bump the kit version.
- Size: audio bytes reported by size.py; music counts in the budget (PROJECT.md §7).
- Tests: tool tests with a generated tone; kit audio test plays an OGG headless.

**Done when:** a fixture game plays an OGG sfx through the kit with the gate green; pushed.

**Out of scope:** choosing or paying for sound sources (step 06).
