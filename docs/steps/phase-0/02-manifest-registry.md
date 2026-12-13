# Phase 0 / 02 — Manifest and registry

**Goal:** A game is described by one small file, and the list of games is generated.

**Tasks**
- Define `game.json` v1: id (lowercase slug), title, template, theme, stage
  (PROJECT.md section 4), version, kit version, locales, viewport, playtest settings
  (episodes, max steps), monetization block (placements and prices as data).
- `tools/manifest.py`: load and validate with short positioned errors
  (`file:field message`); no third-party dependency.
- `tools/registry.py`: `build` regenerates games/REGISTRY.md (one line per game: id,
  stage, gates summary, updated date); `next` prints the game id to advance, in the
  order given in docs/SCHEDULED.md; `changed <base>` lists game ids touched since a
  git ref (for CI).
- Unit tests with fixture manifests (valid, invalid, several stages).

**Done when:** tests green; `registry.py build` on the empty games/ folder produces the
header-only REGISTRY.md; pushed.

**Out of scope:** scaffolding files, gates, Godot code.
