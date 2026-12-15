# Phase 4 / 04 — Art pipeline and export filter

**Goal:** Authored and generated art enters games in one checked way, and exports carry
only what the game needs.

**Tasks**
- Art rules checked by the assets gate: SVG size limits and no external references;
  raster PNG/WebP size and dimension limits; import presets (lossless/WebP, mipmaps off)
  written by the tool, not by hand.
- Style sheet per game (palette.json + art notes in design/) used by the authored-svg
  provider; a contrast check against the palette.
- Export filter: exclude kit bridges and tests (addons/tapowl_kit/bridge, tests) from web
  and Android exports while gates still reach them in the editor; measure the pack before
  and after (size.py).

**Done when:** tide-pools exports without the bridges, every gate and the browser and
emulator runs stay green; pushed.

**Out of scope:** generated raster art from an external service (step 06).
