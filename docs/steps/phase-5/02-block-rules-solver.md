# Phase 5 / 02 — Block template: rules and solver

**Goal:** A turn-based block puzzle follows the rules contract and a solver proves levels.

**Tasks**
- Variant (most reasonable reading of "block", D-016; the user may change it before 04):
  fill a board shape with a given set of polyomino pieces; a move places a piece at a
  cell (with rotation if the level allows it); pieces may be picked back up; win when
  every board cell is covered. No timer, no gravity.
- templates/block/project/rules/rules.gd: state (board mask, pieces, placements), legal
  moves, apply, undo as a pure function of history, win detection; deterministic for a
  seed.
- Solver (GDScript, headless): backtracking that fills the first empty cell, with piece
  symmetry pruning and a node budget; `hint(state)` returns the next placement of a
  solution consistent with the pieces already placed (or "pick up X").
- Rules tests: determinism, illegal placements (overlap, outside, rotation off), undo,
  win, solver on hand-made levels; a block game scaffolds with tools/newgame.py.

**Done when:** rules tests and playtest bots pass on a scaffolded block game; the greedy
bot (hint = solver) wins every hand-made level; pushed.

**Out of scope:** generator, scenes, art.
