# Phase 1 / 08 — Sort template: level generator and difficulty curve

**Goal:** Levels are generated from a seed, proven solvable and ordered by difficulty.

**Tasks**
- Generator: from (seed, level) choose colors, containers and capacity by a curve table;
  shuffle by reverse random moves from a solved state, reject trivial or unsolvable
  results (solver budget).
- Difficulty measure: solver path length and branching; levels sorted so greedy steps
  grow with level (difficulty gate).
- `new_game(seed, level)` uses the generator; tool `tools/levels.py <id> --dump N` writes a
  summary table to the log for review.
- Tune template.json difficulty defaults so solvable and difficulty gates pass.

**Done when:** solvable and difficulty gates pass for 30 levels of a scaffolded sort game;
pushed.

**Out of scope:** scenes, art, hand-designed levels.
