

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

### 07-merge-scenes — done (f1a1c32)
- Has: templates/merge/project/scenes/level.gd (tap_cell, onboarding_target, _tile, _act goal-made feel), menu/result, art (cell, star, pointer, shape_0-7), ui palette/items (9 tile colors), EN/TR po, tests/web_plan.gd
- Next step uses: newgame.create(id, title, "merge"); level.cell_nodes[i].root; rules.hint -> Vector2i(from, to)
- Run: `cd tools && python3 -m unittest test_merge`
- Decision: tap a tile, then an equal neighbor merges into the second; a tile shows its number plus a symbol (shape (n-1) % 8)
- Open/issue: full local run ~10 min (CI godot job limit 20 min); merge is now in test_templates' built set

### 08a-block-brief — done (e43909c)
- Has: games/patchwork (block, kit 0.9.7), design/brief.md + review.json (24/30), stage greybox
- Next step uses: games/patchwork/STATUS.md review notes; `python3 tools/stage.py patchwork advance`
- Run: `python3 tools/verify.py patchwork`
- Decision: theme Patchwork Quilt (user); step 08 split into 08a..08f, one per stage
- Open/issue: brief review notes (star moves definition, undo cap, no rule after 14)

### 08b-block-greybox — done (cf89bd9)
- Has: games/patchwork at stage content (40 levels); templates/block generator clamps the
  row position past the last CURVE row (levels 31+ failed before); rules test checks level 45
- Next step uses: games/patchwork/STATUS.md; tools/asset_add.py; design/style.json
- Run: `python3 tools/stage.py patchwork advance`
- Open/issue: levels 28-40 share one difficulty (brief caps at 8 patches)

### 08c-block-content — done (809980e)
- Has: games/patchwork themed EN/TR, level.gd intro_key(level), menu.gd quilt view
  (current_quilt, sewn_squares, finished_quilts); stage polish
- Next step uses: games/patchwork/STATUS.md; tools/asset_add.py (authored-svg, synth); tools/feel.py
- Run: `python3 tools/stage.py patchwork advance`
- Decision: art moves from content to polish (as in tide-pools); step files 08c/08d updated
- Fix: CI games job failed on polish (feel not reviewed yet); it now runs verify --passed (D-049)

### 08d-block-polish — done (7fcd43c)
- Has: games/patchwork art (prints, hoop, button, linen), palette/items/style.json, OGG
  sounds, design/feel.json 13/13; stage verified
- Next step uses: tools/store.py (listing + screenshots), `python3 tools/stage.py patchwork advance`
- Run: `python3 tools/verify.py patchwork --stage`
- Open/issue: tray prints are small at 18 css px per block (readable by color + footprint)

### 08e-block-verified — done (2bd8949)
- Has: games/patchwork store listing + screenshots; 14/14 gates; stage demo; interim report 3
- Next step uses: web workflow (Pages publish of demo games), android workflow, web_play --url
- Run: `python3 tools/store.py patchwork check`
- Open/issue: screenshots 0.8 MB (linen texture compresses worse than tide-pools' 0.3 MB)

### 08f-block-demo — done (26ce6b6)
- Has: patchwork Pages demo (web_play --url won level 1) and Android CI green (APK/AAB,
  emulator level 1 won); no code change in this step
- Next step uses: 09-merge-game: theme proposals to the user first, then 09a..09f as in 08
- Run: `python3 tools/web_play.py patchwork --url https://muskec06.github.io/tapowl/patchwork/`
- Open/issue: Google API key is a network secret of the cloud environment (host
  generativelanguage.googleapis.com, injected by the proxy; never in the repo); tested
  2026-12-17: text and image generation work; provider tool is phase-4/06; CI godot 13/20 min

### 09a-merge-brief — done (f485e82)
- Has: games/seed-garden (merge, kit 0.9.7), design/brief.md + review.json (24/30), stage greybox
- Next step uses: games/seed-garden/STATUS.md review notes; tools/levels.py seed-garden --dump 30
- Run: `python3 tools/stage.py seed-garden advance`
- Decision: theme Seed Garden, hand-written SVG art (user); step 09 split into 09a..09f
- Open/issue: stages 8-9 may be unreachable with the curve (max 7 merges): check in greybox

### 09b-merge-greybox — done (ab85e28)
- Has: games/seed-garden at stage content; no code change (template rules match the brief)
- Next step uses: level.gd intro line (as patchwork intro_key), menu meta view (as patchwork menu.gd)
- Run: `python3 tools/levels.py seed-garden --dump 30`
- Open/issue: goals reach stage 5 only; stages 6-9 are a bonus beyond the goal

### 09c-merge-content — done (6a974bd)
- Has: games/seed-garden themed EN/TR, intro_key(level), menu garden row (rules/garden.gd);
  stage polish; interim report 4
- Next step uses: tools/asset_add.py authored-svg + synth; tools/feel.py; design/style.json
- Run: `python3 tools/stage.py seed-garden advance`
