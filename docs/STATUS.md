# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-6/03-idea-to-game
**Report counter:** 2 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-18-phase-5-final.md
**Completed phases:** 0, 1, 2, 3, 4, 5 (tables in docs/history/phase-0.md … phase-5.md; 4/06 open)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | done |
| 2 | First game end to end | done |
| 3 | Android (build, emulator, size) | done |
| 4 | Asset pipeline (audio, generated art) | done |
| 5 | More templates (block, merge) | done |
| 6 | Automation (idea queue, scheduled tasks) | active |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 6 — Automation (idea queue, scheduled tasks)

Ideas are checked and reviewed before they enter the queue; one command starts a game
from an idea; the scheduled tasks are created only after dry runs and the user's approval
(07). Carried over: phase-4/06-external-providers waits on the user.

| Step | Status | Commit |
| --- | --- | --- |
| [01-idea-check](steps/phase-6/01-idea-check.md) | done | c774465 |
| [02-idea-review](steps/phase-6/02-idea-review.md) | done | 6d5f034 |
| [03-idea-to-game](steps/phase-6/03-idea-to-game.md) | pending | |
| [04-stage-runbook](steps/phase-6/04-stage-runbook.md) | pending | |
| [05-scout-dry-run](steps/phase-6/05-scout-dry-run.md) | pending | |
| [06-advance-dry-run](steps/phase-6/06-advance-dry-run.md) | pending | |
| [07-scheduled-tasks](steps/phase-6/07-scheduled-tasks.md) | pending | |
| [08-automation-health](steps/phase-6/08-automation-health.md) | pending | |
| [09-phase-7-plan](steps/phase-6/09-phase-7-plan.md) | pending | |

## Latest handoff notes

### 02-idea-review — done (6d5f034)
- Has: docs/idea-rubric.md (6 criteria, pass >= 22, none < 3, store_safety >= 4);
  tools/ideas.py review_line/record/review_problems/idea_hash; check() now needs a
  passing, current "- Review:" line; README and SCHEDULED scout prompt name the review
- Next step uses: ideas.check(paths), ideas.fields/template_of/slug_of, newgame.py, registry.build
- Run: `python3 tools/ideas.py review ideas/<file> record '<json>'`
- Decision: D-050 idea review gates the queue

### 01-idea-check — done (c774465)
- Has: tools/ideas.py (problems(name, text), check(paths), fields, template_of, idea_files,
  GAME_TEMPLATES); registry.list_ideas(root, skipped) leaves failing ideas out, `next`
  prints "skip idea <file>: ..." to stderr; CI tools job runs `ideas.py check`
- Next step uses: ideas.check/fields; review.py brief_hash/record pattern for the idea review
- Run: `python3 tools/ideas.py check`
- Decision: an idea's Template must be a built template (sort, block, merge); README updated

### 10-phase-6-plan — done (eaf117e)
- Has: docs/steps/phase-6/01..09 (idea check, idea review, idea to game, stage runbook,
  scout and advance dry runs, scheduled tasks, automation health, Phase 7 plan); Phase 5
  table in docs/history/phase-5.md; docs/reports/2026-12-18-phase-5-final.md
- Next step uses: ideas/README.md format, tools/registry.py (list_ideas, pick_next), manifest.TEMPLATES
- Run: `python3 tools/progress.py`
- Open/issue: 07 asks the user first (scheduled runs use plan quota, unattended push)

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
