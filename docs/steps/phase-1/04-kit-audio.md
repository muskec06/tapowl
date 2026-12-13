# Phase 1 / 04 — Kit: audio

**Goal:** Sound with buses, pooling and settings, ready for assets that arrive later.

**Tasks**
- audio: Master/Music/SFX buses created at startup; SFX pool (N players) with
  `Audio.play(name, pitch_jitter)`; music crossfade; mute toggles saved via save.
- Sound names map to files through a per-game table; missing files log once, never crash.
- Placeholder SFX generated in code (short synth blips) so games are not silent before
  Phase 4; record them in assets.json as "generated in code".
- Web: start audio on first input (browser autoplay rule).

**Done when:** tests green; blank plays SFX on button press in the web export; pushed.

**Out of scope:** asset providers (Phase 4), music composition.
