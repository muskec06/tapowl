# Phase 1 / 07 — Sort template: rules and solver

**Goal:** The sort puzzle rules follow the rules contract and a solver proves levels.

**Tasks**
- templates/sort/project/rules/rules.gd: containers with capacity, items by color; move
  top run onto empty or matching top; win when every container is empty or full of one
  color; undo as a pure function of history; optional locked slots/hidden items as flags.
- Solver (GDScript, headless): BFS/A* with state hashing and canonical container order;
  returns a move list or "unsolvable" within a node budget; `hint(state)` uses it.
- Rules tests: determinism, illegal moves, undo, win detection, solver on hand-made levels.

**Done when:** rules tests and playtest bots pass on a scaffolded sort game; greedy bot
(hint = solver) wins every hand-made level; pushed.

**Out of scope:** level generator, scenes, art.
