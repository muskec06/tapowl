# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-5/01-template-contract
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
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
| [01-template-contract](steps/phase-5/01-template-contract.md) | pending | |
| [02-block-rules-solver](steps/phase-5/02-block-rules-solver.md) | pending | |
| [03-block-generator](steps/phase-5/03-block-generator.md) | pending | |
| [04-block-scenes](steps/phase-5/04-block-scenes.md) | pending | |
| [05-merge-rules-solver](steps/phase-5/05-merge-rules-solver.md) | pending | |
| [06-merge-generator](steps/phase-5/06-merge-generator.md) | pending | |
| [07-merge-scenes](steps/phase-5/07-merge-scenes.md) | pending | |
| [08-block-game](steps/phase-5/08-block-game.md) | pending | |
| [09-merge-game](steps/phase-5/09-merge-game.md) | pending | |
| [10-phase-6-plan](steps/phase-5/10-phase-6-plan.md) | pending | |

## Latest handoff notes

### 08-phase-5-plan — done (d4e5c96)
- Has: docs/steps/phase-5/01..10 (template contract; block rules/generator/scenes; merge
  rules/generator/scenes; one block and one merge game; Phase 6 plan); Phase 4 table in
  docs/history/phase-4.md; docs/reports/2026-12-15-phase-4-final.md
- Next step uses: templates/sort (reference template), tools/newgame.py, verify STAGE_GATES
- Run: python3 tools/progress.py
- Decision: block = fill the board with polyominoes; merge = equal tiles merge, seeded
  visible queue (reasonable reading of D-016; the user may change them before 02/05)
- Open/issue: phase-4/06 waits on the user

### 07-game-assets — done (4f58380)
- Has: kit 0.9.6 Feel.drift(node, offset, time) / Feel.breathe(node, amount, time) (looping
  idle tweens, null under reduce motion); tide-pools OGG sfx + audio/sounds.json, idle life
- Next step uses: games/tide-pools/STATUS.md (sizes, feel 13/13), docs/history/phase-4.md
- Run: python3 tools/verify.py tide-pools (14/14)
- Decision: 06-external-providers waits on the user (external/paid service choice)
- Open/issue: android nightly cron still unconfirmed; GDScript-set colors not style-checked

### 05-licensed-font — done (51ae313)
- Has: kit 0.9.5 kit/ui/fonts (nunito.ttf: Nunito 700 subset 30 KB, OFL.txt, fonts.json,
  .import); UI.load_font() → theme default + ThemeDB.fallback_font; tools/font.py (build,
  cmap, missing, check_project); gate_i18n fails on glyphs the kit font lacks
- Next step uses: font.cmap(path), font.missing(texts, points), kit/ui/fonts/fonts.json
- Run: python3 tools/font.py check [<id>] | build <source.ttf> (fonttools 4.55.3, dev only)
- Decision: D-045. tide-pools hint text lost "→" (not in Nunito); web download +20 KB
- Open/issue: source fetched from google/fonts main (sha256 pinned in fonts.json)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
