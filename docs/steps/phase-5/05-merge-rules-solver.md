# Phase 5 / 05 — Merge template: rules and solver

**Goal:** A turn-based merge puzzle follows the rules contract and a solver proves levels.

**Tasks**
- Variant (D-016 "merge", turn-based; the user may change it before 07): a grid of
  tiles with levels; a move merges two equal tiles that are adjacent (or connected by a
  path, per level flag) into one tile of the next level; new tiles come only from a
  seeded queue shown in advance (no hidden randomness); win when the goal tiles are made
  within the move limit; blocked cells as an optional flag.
- templates/merge/project/rules/rules.gd: state, legal moves, apply, undo as a pure
  function of history, win/lose detection; deterministic for a seed.
- Solver (GDScript, headless): best-first search with state hashing and a node budget;
  `hint(state)` returns the next merge of a found solution.
- Rules tests: determinism, illegal merges, queue order, undo, win/lose, solver on
  hand-made levels; a merge game scaffolds with tools/newgame.py.

**Done when:** rules tests and playtest bots pass on a scaffolded merge game; the greedy
bot wins every hand-made level; pushed.

**Out of scope:** generator, scenes, art.
