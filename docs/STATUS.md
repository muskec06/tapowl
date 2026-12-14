# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-1/10-gates-ui
**Report counter:** 1 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-1-interim-2.md
**Completed phases:** 0 (table in docs/history/phase-0.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | active |
| 2 | First game end to end | pending |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 1 — Kit and first template

| Step | Status | Commit |
| --- | --- | --- |
| [01-kit-flow-save](steps/phase-1/01-kit-flow-save.md) | done | 5e74025 |
| [02-kit-ui-theme](steps/phase-1/02-kit-ui-theme.md) | done | aa39746 |
| [03-kit-feel](steps/phase-1/03-kit-feel.md) | done | 8c42de8 |
| [04-kit-audio](steps/phase-1/04-kit-audio.md) | done | 9ada060 |
| [05-kit-i18n](steps/phase-1/05-kit-i18n.md) | done | 30294f4 |
| [06-kit-monetization](steps/phase-1/06-kit-monetization.md) | done | e8dab89 |
| [07-sort-rules-solver](steps/phase-1/07-sort-rules-solver.md) | done | e9c7dd6 |
| [08-sort-generator](steps/phase-1/08-sort-generator.md) | done | facd391 |
| [09-sort-scenes](steps/phase-1/09-sort-scenes.md) | done | 924c2a2 |
| [10-gates-ui](steps/phase-1/10-gates-ui.md) | pending | |
| [11-phase-2-plan](steps/phase-1/11-phase-2-plan.md) | pending | |

## Latest handoff notes

### 09-sort-scenes — done (924c2a2)
- Has: sort scenes/level.gd (tubes from state, tap select/move, undo 3 free then rewarded,
  restart, hint = rewarded selection), result.gd (stars); art/*.svg (item, 8 shapes, tube,
  star) in assets.json; ui/items.json colors; rules.result stars vs par, complete_tubes
- Next step uses: tools/web_play.py <id> (game's tests/web_plan.gd prints PLAN taps/shots)
- Run: python3 tools/web_play.py <id> --scale 2 (shots in games/<id>/build/logs/web_play)
- Decision: one shape per color for color-blind play; browser run checked locally only
  (level 1 solved in 7 taps pairs, 3 stars, no console errors); not in CI yet

### 08-sort-generator — done (facd391)
- Has: templates/sort/project/rules/generator.gd (CURVE, band_start, generate(level) cached,
  deal, trivial, branching); rules.from_spec(spec, seed); levels.gd now solver fixtures;
  kit/bridge/levels_dump.gd + tools/levels.py (dump, table); sort playtest levels 30; kit 0.8.0
- Next step uses: rules.new_game/apply/undo/hint/visible_items/move_amount for the scenes
- Run: python3 tools/levels.py <id> --dump 30 (table in games/<id>/build/logs/)
- Decision: D-027; tubes dealt from a shuffled solved set (not reverse moves): same shape
  every time, solver proves it anyway; 30 levels: 3→7 colors, steps 7→25, all in band

### 07-sort-rules-solver — done (e9c7dd6)
- Has: templates/sort/project/rules/{rules.gd (Vector2i(from,to) moves, undo, unlock,
  visible_items, hint), solver.gd (weighted A*, canonical keys, node budget), levels.gd (5 hand-made)};
  greybox level scene (tubes as buttons); template.json; tools/test_sort.py
- Next step uses: Solver.solve(state, budget) -> {solved, moves, nodes, reason}; levels.gd LEVELS format
- Run: cd tools && python3 -m unittest -q test_sort
- Decision: sort random_max_win 1.0 for now (random rarely loses with 2 empty tubes); 08 must
  measure difficulty from solver steps/dead ends instead; hint = solver path, not always shortest

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
