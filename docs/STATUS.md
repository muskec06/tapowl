# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-5/08b-block-greybox
**Report counter:** 3 completed steps (interim report at 4; phase report at phase end)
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
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | done | a54762d |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | done | f1a1c32 |
| [08a-block-brief](steps/phase-5/08a-block-brief.md) | done | COMMIT |
| [08b-block-greybox](steps/phase-5/08b-block-greybox.md) | pending |  |
| [08c-block-content](steps/phase-5/08c-block-content.md) | pending |  |
| [08d-block-polish](steps/phase-5/08d-block-polish.md) | pending |  |
| [08e-block-verified](steps/phase-5/08e-block-verified.md) | pending |  |
| [08f-block-demo](steps/phase-5/08f-block-demo.md) | pending |  |
| [09-merge-game](steps/phase-5/09-merge-game.md) | pending | |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | pending | |

## Latest handoff notes

### 07-merge-scenes — done (f1a1c32)
- Has: templates/merge/project/scenes/level.gd (tap_cell, onboarding_target, _tile, _act goal-made feel), menu/result, art (cell, star, pointer, shape_0-7), ui palette/items (9 tile colors), EN/TR po, tests/web_plan.gd
- Next step uses: newgame.create(id, title, "merge"); level.cell_nodes[i].root; rules.hint -> Vector2i(from, to)
- Run: `cd tools && python3 -m unittest test_merge`
- Decision: tap a tile, then an equal neighbor merges into the second; a tile shows its number plus a symbol (shape (n-1) % 8)
- Open/issue: full local run ~10 min (CI godot job limit 20 min); merge is now in test_templates' built set

### 06-merge-generator — done (a54762d)
- Has: templates/merge/project/rules/generator.gd (CURVE, band_start, generate, deal, playout_goal, summary); rules.new_game uses it
- Next step uses: Generator.generate(level) -> {board, queue, goal, moves, steps}; Rules hint/undo/result
- Run: `cd tools && python3 -m unittest test_merge`
- Decision: steps band = 1 + floor((level-1)*0.22), cap 7; playout goal 2 steps past the band; moves = steps + slack; 30 levels in ~14 s
- Open/issue: CI godot job timeout raised to 20 min (merge gates add ~4 min); full local run ~8.5 min

### 05-merge-rules-solver — done (b7d0275)
- Has: templates/merge/project/rules/ rules.gd (from_spec, legal_actions, is_legal,
  neighbors, apply, next_tile, moves_left, hint, undo; BLOCKED -1, EMPTY 0), solver.gd
  (key, solve(state, budget) -> {solved, moves, nodes, reason}), levels.gd (6)
- Next step uses: spec {board: [rows "1-9.#"], queue, goal: [[level, count]], moves};
  new_game() still cycles levels.gd; Solver nodes and solution length for difficulty
- Run: python3 -m unittest discover -s tools -q (test_merge)
- Decision: D-048 (merge variant; user asked Claude to decide)
- Open/issue: random bot wins the small fixtures; full local test run ~7.5 min

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
