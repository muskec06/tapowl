# Phase 5 / 06 — Merge template: level generator and difficulty curve

**Goal:** Merge levels are generated from a seed, proven solvable and ordered by difficulty.

**Tasks**
- Generator: from (seed, level) pick grid size, start tiles, queue, goal and move limit
  by a curve table; build backwards from a goal where possible, then confirm with the
  solver; reject trivial or unprovable levels.
- Difficulty measure: solver path length, slack in the move limit and branching; levels
  ordered so difficulty grows (difficulty gate).
- `new_game(seed, level)` uses the generator; `tools/levels.py --dump` works for merge;
  template.json playtest defaults tuned so solvable and difficulty gates pass.

**Done when:** solvable and difficulty gates pass for 30 levels of a scaffolded merge
game; pushed.

**Out of scope:** scenes, art, hand-designed levels.
