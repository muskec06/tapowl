

### 07-sort-rules-solver — done (e9c7dd6)
- Has: templates/sort/project/rules/{rules.gd (Vector2i(from,to) moves, undo, unlock,
  visible_items, hint), solver.gd (weighted A*, canonical keys, node budget), levels.gd (5 hand-made)};
  greybox level scene (tubes as buttons); template.json; tools/test_sort.py
- Next step uses: Solver.solve(state, budget) -> {solved, moves, nodes, reason}; levels.gd LEVELS format
- Run: cd tools && python3 -m unittest -q test_sort
- Decision: sort random_max_win 1.0 for now (random rarely loses with 2 empty tubes); 08 must
  measure difficulty from solver steps/dead ends instead; hint = solver path, not always shortest
