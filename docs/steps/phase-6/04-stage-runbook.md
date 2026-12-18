# Phase 6 / 04 — Stage runbook

**Goal:** A fresh session with no memory knows exactly what one game step does at each
stage, as learned from patchwork (08a-f) and seed-garden (09a-f).

**Tasks**
- docs/GAME_STEPS.md (at most 80 lines): per stage the tasks, commands (newgame, review
  with a fresh agent, levels.py, asset_add, feel.py shots/record, store.py, stage.py
  advance, web_play --url), the gates it must pass and the common pitfalls (labels in
  HBox, contrast pairs, SVG colors in style.json, block levels past the last curve row).
- tools/stage.py `<id> todo`: prints the stage's checklist and the failing gates of the
  next advance, without changing anything.
- When a game needs a product decision (theme pick, license, paid asset) the step
  writes a "Needs the user" line in the game's STATUS.md and stops (SCHEDULED.md limits).
- Tests for `todo` on games at each stage (temporary root).

**Done when:** tool tests green; SCHEDULED.md advance prompt points at GAME_STEPS.md; pushed.

**Out of scope:** changing gates or templates.
