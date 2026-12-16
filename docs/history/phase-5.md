

### 02-block-rules-solver — done (785e95c)
- Has: templates/block/project/rules/ rules.gd (from_spec, legal_actions, apply, is_legal,
  fits, hint, undo, piece_cells, placement_key), shapes.gd (parse, rotated, orientations),
  solver.gd (solve(state, budget) -> {solved, moves, nodes, backtracks}), levels.gd (6)
- Next step uses: Shapes.*, Solver.solve nodes/backtracks for difficulty; new_game() still
  cycles levels.gd until generator.gd exists; spec {board: [rows], pieces, rotate}
- Run: python3 -m unittest tools.test_block (from tools/: test_block)
- Decision: D-047 (fill-the-board variant; user asked Claude to decide)
