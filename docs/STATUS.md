# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-2/01-brief-rubric
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-1-final.md
**Completed phases:** 0, 1 (tables in docs/history/phase-0.md, phase-1.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | active |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 2 — First game end to end

Game steps (02, 03, 04, 06, 08, 09) run as CLAUDE.md "Game step" on the game that
`tools/registry.py next` names.

| Step | Status | Commit |
| --- | --- | --- |
| [01-brief-rubric](steps/phase-2/01-brief-rubric.md) | pending | |
| [02-game-brief](steps/phase-2/02-game-brief.md) | pending | |
| [03-game-greybox](steps/phase-2/03-game-greybox.md) | pending | |
| [04-game-content](steps/phase-2/04-game-content.md) | pending | |
| [05-feel-checklist](steps/phase-2/05-feel-checklist.md) | pending | |
| [06-game-polish](steps/phase-2/06-game-polish.md) | pending | |
| [07-store-assets](steps/phase-2/07-store-assets.md) | pending | |
| [08-game-verified](steps/phase-2/08-game-verified.md) | pending | |
| [09-game-demo](steps/phase-2/09-game-demo.md) | pending | |
| [10-phase-3-plan](steps/phase-2/10-phase-3-plan.md) | pending | |

## Latest handoff notes

### 11-phase-2-plan — done (66472da)
- Has: docs/steps/phase-2/01..10 (platform: brief-rubric, feel-checklist, store-assets,
  phase-3-plan; game steps: brief, greybox, content, polish, verified, demo); Phase 1 table
  and notes 01–08 in docs/history/phase-1.md; Phase 1 final report
- Next step uses: verify.STAGE_GATES, tools/registry.py next, tools/newgame.py, web_play
- Decision: first game's theme/title is product direction → step 02 asks the user
- Open/issue: steps 08–10 had truncated docs/history/phase-1.md (open 'w' before read); rebuilt from git

### 10-gates-ui — done (fe030f6)
- Has: kit/bridge/ui_dump.gd (UI/LINKS lines), kit/bridge/onboarding.gd, Flow.dry_run/requests;
  verify gates input, onboarding, readability (input_problems, readability_problems, contrast)
  in STAGE_GATES polish+; level screens of blank and sort gain a Menu button and
  onboarding_target() (sort: arrow pointer + TUTORIAL text on level 1); kit 0.9.0
- Next step uses: verify --stage polish now needs all 10 gates
- Run: python3 tools/verify.py <id> --only input,onboarding,readability
- Decision: D-028; minimum text 14 css px (caption role), body stays 16 (D-024)

### 09-sort-scenes — done (924c2a2)
- Has: sort scenes/level.gd (tubes from state, tap select/move, undo 3 free then rewarded,
  restart, hint = rewarded selection), result.gd (stars); art/*.svg (item, 8 shapes, tube,
  star) in assets.json; ui/items.json colors; rules.result stars vs par, complete_tubes
- Next step uses: tools/web_play.py <id> (game's tests/web_plan.gd prints PLAN taps/shots)
- Run: python3 tools/web_play.py <id> --scale 2 (shots in games/<id>/build/logs/web_play)
- Decision: one shape per color for color-blind play; browser run checked locally only
  (level 1 solved in 7 taps pairs, 3 stars, no console errors); not in CI yet

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
