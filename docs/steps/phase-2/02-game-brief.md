# Phase 2 / 02 — Game step: brief for the first game

**Goal:** The first game exists at stage brief with a reviewed brief.

**Tasks** (game step, CLAUDE.md "Game step")
- `python3 tools/registry.py next` → idea:0001-sort-puzzle; pick an original theme and
  title; `tools/newgame.py` with template sort; delete the idea file in the same commit.
- Theme and title are product direction: propose 2–3 original options to the user and
  wait for the choice before writing the brief.
- Write design/brief.md from the template; run the reviewer subagent; revise until the
  rubric passes; store design/review.json.
- Title, theme and short pitch in EN and TR; no names of existing games or brands (D-006).
- Game STATUS.md handoff note; `tools/stage.py <id> advance` → greybox.

**Done when:** game.json stage is greybox, brief gate passes, REGISTRY updated; pushed.

**Out of scope:** art, levels beyond the template defaults.
