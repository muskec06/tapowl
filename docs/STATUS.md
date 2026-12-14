# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-2/05-feel-checklist
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-2-interim.md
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
| [01-brief-rubric](steps/phase-2/01-brief-rubric.md) | done | eda590c |
| [02-game-brief](steps/phase-2/02-game-brief.md) | done | 5ed3752 |
| [03-game-greybox](steps/phase-2/03-game-greybox.md) | done | 262c0ec |
| [04-game-content](steps/phase-2/04-game-content.md) | done | 1752187 |
| [05-feel-checklist](steps/phase-2/05-feel-checklist.md) | pending | |
| [06-game-polish](steps/phase-2/06-game-polish.md) | pending | |
| [07-store-assets](steps/phase-2/07-store-assets.md) | pending | |
| [08-game-verified](steps/phase-2/08-game-verified.md) | pending | |
| [09-game-demo](steps/phase-2/09-game-demo.md) | pending | |
| [10-phase-3-plan](steps/phase-2/10-phase-3-plan.md) | pending | |

## Latest handoff notes

### 01-brief-rubric — done (eda590c)
- Has: tools/scaffold/design/brief.md (7 sections), docs/rubric.md (6 criteria, pass 22/30,
  min 3), tools/review.py (record, check, brief_hash), verify gate `brief` (brief stage),
  tools/stage.py (advance: stage gates recorded, next stage, game STATUS row, REGISTRY)
- Next step uses: newgame → write brief → reviewer subagent with rubric + brief only →
  `review.py <id> record '<json>'` → `stage.py <id> advance`
- Run: python3 tools/stage.py <id> advance
- Decision: D-029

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

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
