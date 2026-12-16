

### 02-block-rules-solver — done (785e95c)
- Has: templates/block/project/rules/ rules.gd (from_spec, legal_actions, apply, is_legal,
  fits, hint, undo, piece_cells, placement_key), shapes.gd (parse, rotated, orientations),
  solver.gd (solve(state, budget) -> {solved, moves, nodes, backtracks}), levels.gd (6)
- Next step uses: Shapes.*, Solver.solve nodes/backtracks for difficulty; new_game() still
  cycles levels.gd until generator.gd exists; spec {board: [rows], pieces, rotate}
- Run: python3 -m unittest tools.test_block (from tools/: test_block)
- Decision: D-047 (fill-the-board variant; user asked Claude to decide)

### 03-block-generator — done (e4d586c)
- Has: templates/block/project/rules/generator.gd (CURVE, params, row_index, generate,
  cut_board, trivial, start_state, rows_of, summary); rules.new_game uses it
- 30 levels: boards 3x2..6x5, pieces 2..8 (never drop), rotation from 11, holes from 14;
  effort (backtracks) rises within each curve row; generation ~6 s for 30 levels
- Next step uses: rules.piece_cells, state width/height/cells/pieces/placed, hint()
- Run: python3 tools/levels.py <id> --dump 30
- Open/issue: random bot wins the tiny early boards (random_max_win 1.0, as in sort)

### 04-block-scenes — done (c58717e)
- Has: templates/block/project/scenes/level.gd (tap_piece, tap_cell, placement_at,
  piece_rot, onboarding_target, _on_rotate/_on_hint), menu/result, art cell.svg block.svg,
  EN/TR, tests/web_plan.gd; template.json assets + style; block is "built" in test_templates
- Next step uses: the sort/block scene pattern (top bar, goal, play area, bar; kit Feel,
  Audio, Ads), web_plan.gd shape, test_block.py layout for test_merge.py
- Run: python3 -m unittest discover -s tools -q (test_block, test_templates)
- Open/issue: ui_dump gates lay out level 1 only (Turn button checked by screenshot);
  interim report docs/reports/2026-12-16-phase-5-interim.md

### 05-merge-rules-solver — done (b7d0275)
- Has: templates/merge/project/rules/ rules.gd (from_spec, legal_actions, is_legal,
  neighbors, apply, next_tile, moves_left, hint, undo; BLOCKED -1, EMPTY 0), solver.gd
  (key, solve(state, budget) -> {solved, moves, nodes, reason}), levels.gd (6)
- Next step uses: spec {board: [rows "1-9.#"], queue, goal: [[level, count]], moves};
  new_game() still cycles levels.gd; Solver nodes and solution length for difficulty
- Run: python3 -m unittest discover -s tools -q (test_merge)
- Decision: D-048 (merge variant; user asked Claude to decide)
- Open/issue: random bot wins the small fixtures; full local test run ~7.5 min

### 06-merge-generator — done (a54762d)
- Has: templates/merge/project/rules/generator.gd (CURVE, band_start, generate, deal, playout_goal, summary); rules.new_game uses it
- Next step uses: Generator.generate(level) -> {board, queue, goal, moves, steps}; Rules hint/undo/result
- Run: `cd tools && python3 -m unittest test_merge`
- Decision: steps band = 1 + floor((level-1)*0.22), cap 7; playout goal 2 steps past the band; moves = steps + slack; 30 levels in ~14 s
- Open/issue: CI godot job timeout raised to 20 min (merge gates add ~4 min); full local run ~8.5 min
