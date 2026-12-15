# Phase 5 / 03 — Block template: level generator and difficulty curve

**Goal:** Block levels are generated from a seed, proven solvable and ordered by difficulty.

**Tasks**
- Generator: from (seed, level) pick a board shape and size by a curve table, cut it
  into polyominoes (random growth from seeds, piece sizes per curve), shuffle the piece
  order; reject levels the solver cannot prove within budget or that are trivial.
- Difficulty measure: solver nodes/backtracks and piece count; levels ordered so greedy
  steps and solver effort grow (difficulty gate).
- `new_game(seed, level)` uses the generator; `tools/levels.py <id> --dump N` works for
  block; template.json playtest defaults tuned so solvable and difficulty gates pass.

**Done when:** solvable and difficulty gates pass for 30 levels of a scaffolded block
game; pushed.

**Out of scope:** scenes, art, hand-designed levels.
