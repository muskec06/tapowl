## Phase 5 — More templates (block, merge)

Steps 08 and 09 are game steps (one stage per session; split into NNa.. as needed); theme
proposals go to the user first. Carried over: phase-4/06-external-providers waits on the
user (external/paid services) and runs when the user decides.

| Step | Status | Commit |
| --- | --- | --- |
| [01-template-contract](steps/phase-5/01-template-contract.md) | done | 18bc766 |
| [02-block-rules-solver](steps/phase-5/02-block-rules-solver.md) | done | 785e95c |
| [03-block-generator](steps/phase-5/03-block-generator.md) | done | e4d586c |
| [04-block-scenes](steps/phase-5/04-block-scenes.md) | done | c58717e |
| [05-merge-rules-solver](steps/phase-5/05-merge-rules-solver.md) | done | b7d0275 |
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | done | a54762d |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | done | f1a1c32 |
| [08a-block-brief](steps/phase-5/08a-block-brief.md) | done | e43909c |
| [08b-block-greybox](steps/phase-5/08b-block-greybox.md) | done | cf89bd9 |
| [08c-block-content](steps/phase-5/08c-block-content.md) | done | 809980e |
| [08d-block-polish](steps/phase-5/08d-block-polish.md) | done | 7fcd43c |
| [08e-block-verified](steps/phase-5/08e-block-verified.md) | done | 2bd8949 |
| [08f-block-demo](steps/phase-5/08f-block-demo.md) | done | 26ce6b6 |
| [09a-merge-brief](steps/phase-5/09a-merge-brief.md) | done | f485e82 |
| [09b-merge-greybox](steps/phase-5/09b-merge-greybox.md) | done | ab85e28 |
| [09c-merge-content](steps/phase-5/09c-merge-content.md) | done | 6a974bd |
| [09d-merge-polish](steps/phase-5/09d-merge-polish.md) | done | fa88de4 |
| [09e-merge-verified](steps/phase-5/09e-merge-verified.md) | done | 1624a3a |
| [09f-merge-demo](steps/phase-5/09f-merge-demo.md) | done | d4a2020 |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | done | eaf117e |

## Handoff notes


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

### 09d-merge-polish — done (fa88de4)
- Has: games/seed-garden plant art 1-9, soil/frame/stone/grass, palette/items/style.json,
  OGG sounds, design/feel.json 13/13; stage verified
- Next step uses: tools/store.py seed-garden init|shots|check; stage.py advance
- Run: `python3 tools/verify.py seed-garden --stage`

### 09e-merge-verified — done (1624a3a)
- Has: games/seed-garden store/listing.json EN/TR, 4 store screenshots (0.33 MB); 14/14 gates; stage demo
- Next step uses: Pages workflow (as patchwork 08f), android CI build + emulator smoke
- Run: `python3 tools/store.py seed-garden check`
- Open/issue: store shot 03 (level mid) shows level 1 already won, since it needs one merge

### 09f-merge-demo — done (d4a2020)
- Has: seed-garden Pages demo (web_play --url won level 1) and Android CI green (APK/AAB,
  emulator level 1 won); no code change in this step
- Next step uses: docs/steps/phase-5/10-phase-6-plan.md; PROJECT.md phase 6 section
- Run: `python3 tools/web_play.py seed-garden --url https://muskec06.github.io/tapowl/seed-garden/`

### 10-phase-6-plan — done (eaf117e)
- Has: docs/steps/phase-6/01..09 (idea check, idea review, idea to game, stage runbook,
  scout and advance dry runs, scheduled tasks, automation health, Phase 7 plan); Phase 5
  table in docs/history/phase-5.md; docs/reports/2026-12-18-phase-5-final.md
- Next step uses: ideas/README.md format, tools/registry.py (list_ideas, pick_next), manifest.TEMPLATES
- Run: `python3 tools/progress.py`
- Open/issue: 07 asks the user first (scheduled runs use plan quota, unattended push)
