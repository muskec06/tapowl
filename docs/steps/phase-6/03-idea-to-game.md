# Phase 6 / 03 — Idea to game

**Goal:** Starting a game from the queue is one command, so a scheduled run cannot get it
half right.

**Tasks**
- tools/ideas.py `start <file>`: refuses an idea that fails check or review; derives id
  (slug), title, template and theme; runs newgame.py; writes the idea text into
  design/idea.md of the new game; deletes the idea file; regenerates games/REGISTRY.md.
- `registry.py next` output `idea:<file>` is accepted directly by `start`.
- D-016 limit (no more than two consecutive new games on one template) stays in
  registry.py next; `start` refuses a blocked template unless `--force`.
- Tests with a temporary root: start, refused idea, id clash with an existing game.

**Done when:** tool tests green; a test idea becomes a scaffolded game in a temp root; pushed.

**Out of scope:** the brief itself (written in the game's brief step).
