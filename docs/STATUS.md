# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-5/06-merge-generator
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-16-phase-5-interim.md
**Completed phases:** 0, 1, 2, 3, 4 (tables in docs/history/phase-0.md … phase-4.md; 4/06 open)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | done |
| 5 | More templates (block, merge) | active |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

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
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | pending | |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | pending | |
| [08-block-game](steps/phase-5/08-block-game.md) | pending | |
| [09-merge-game](steps/phase-5/09-merge-game.md) | pending | |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | pending | |

## Latest handoff notes

### 05-merge-rules-solver — done (b7d0275)
- Has: templates/merge/project/rules/ rules.gd (from_spec, legal_actions, is_legal,
  neighbors, apply, next_tile, moves_left, hint, undo; BLOCKED -1, EMPTY 0), solver.gd
  (key, solve(state, budget) -> {solved, moves, nodes, reason}), levels.gd (6)
- Next step uses: spec {board: [rows "1-9.#"], queue, goal: [[level, count]], moves};
  new_game() still cycles levels.gd; Solver nodes and solution length for difficulty
- Run: python3 -m unittest discover -s tools -q (test_merge)
- Decision: D-048 (merge variant; user asked Claude to decide)
- Open/issue: random bot wins the small fixtures; full local test run ~7.5 min

### 04-block-scenes — done (c58717e)
- Has: templates/block/project/scenes/level.gd (tap_piece, tap_cell, placement_at,
  piece_rot, onboarding_target, _on_rotate/_on_hint), menu/result, art cell.svg block.svg,
  EN/TR, tests/web_plan.gd; template.json assets + style; block is "built" in test_templates
- Next step uses: the sort/block scene pattern (top bar, goal, play area, bar; kit Feel,
  Audio, Ads), web_plan.gd shape, test_block.py layout for test_merge.py
- Run: python3 -m unittest discover -s tools -q (test_block, test_templates)
- Open/issue: ui_dump gates lay out level 1 only (Turn button checked by screenshot);
  interim report docs/reports/2026-12-16-phase-5-interim.md

### 03-block-generator — done (e4d586c)
- Has: templates/block/project/rules/generator.gd (CURVE, params, row_index, generate,
  cut_board, trivial, start_state, rows_of, summary); rules.new_game uses it
- 30 levels: boards 3x2..6x5, pieces 2..8 (never drop), rotation from 11, holes from 14;
  effort (backtracks) rises within each curve row; generation ~6 s for 30 levels
- Next step uses: rules.piece_cells, state width/height/cells/pieces/placed, hint()
- Run: python3 tools/levels.py <id> --dump 30
- Open/issue: random bot wins the tiny early boards (random_max_win 1.0, as in sort)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
