# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-5/04-block-scenes
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-15-phase-4-final.md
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
| [04-block-scenes](steps/phase-5/04-block-scenes.md) | pending | |
| [05-merge-rules-solver](steps/phase-5/05-merge-rules-solver.md) | pending | |
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | pending | |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | pending | |
| [08-block-game](steps/phase-5/08-block-game.md) | pending | |
| [09-merge-game](steps/phase-5/09-merge-game.md) | pending | |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | pending | |

## Latest handoff notes

### 03-block-generator — done (e4d586c)
- Has: templates/block/project/rules/generator.gd (CURVE, params, row_index, generate,
  cut_board, trivial, start_state, rows_of, summary); rules.new_game uses it
- 30 levels: boards 3x2..6x5, pieces 2..8 (never drop), rotation from 11, holes from 14;
  effort (backtracks) rises within each curve row; generation ~6 s for 30 levels
- Next step uses: rules.piece_cells, state width/height/cells/pieces/placed, hint()
- Run: python3 tools/levels.py <id> --dump 30
- Open/issue: random bot wins the tiny early boards (random_max_win 1.0, as in sort)

### 02-block-rules-solver — done (785e95c)
- Has: templates/block/project/rules/ rules.gd (from_spec, legal_actions, apply, is_legal,
  fits, hint, undo, piece_cells, placement_key), shapes.gd (parse, rotated, orientations),
  solver.gd (solve(state, budget) -> {solved, moves, nodes, backtracks}), levels.gd (6)
- Next step uses: Shapes.*, Solver.solve nodes/backtracks for difficulty; new_game() still
  cycles levels.gd until generator.gd exists; spec {board: [rows], pieces, rotate}
- Run: python3 -m unittest tools.test_block (from tools/: test_block)
- Decision: D-047 (fill-the-board variant; user asked Claude to decide)

### 01-template-contract — done (18bc766)
- Has: templates/README.md (template contract); tools/test_templates.py (built(),
  has_levels(), contract checks, headless BASE_GATES + LEVEL_GATES per template);
  kit 0.9.7 bridge/levels_dump.gd (generator summary() or scalars); levels.columns()
- Next step uses: the contract table and rules functions; test_templates picks up
  templates/block automatically once it has project/
- Run: python3 -m unittest discover -s tools -q (test_templates)
- Decision: D-046. Fixed: sort template HINT_TEXT used "→" (not in the kit font)
- Open/issue: tide-pools stays on kit 0.9.6 (bridge-only change; sync with its next step)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
