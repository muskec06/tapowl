# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-6/07-scheduled-tasks
**Report counter:** 2 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-18-phase-6-interim.md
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
| [03-idea-to-game](steps/phase-6/03-idea-to-game.md) | done | 8b3fd1d |
| [04-stage-runbook](steps/phase-6/04-stage-runbook.md) | done | f6bfbcb |
| [05-scout-dry-run](steps/phase-6/05-scout-dry-run.md) | done | 9f30c72 |
| [06-advance-dry-run](steps/phase-6/06-advance-dry-run.md) | done | 59d8060 |
| [07-scheduled-tasks](steps/phase-6/07-scheduled-tasks.md) | partial | a8683eb |
| [08-automation-health](steps/phase-6/08-automation-health.md) | pending | |
| [09-phase-7-plan](steps/phase-6/09-phase-7-plan.md) | pending | |

## Latest handoff notes

### 07-scheduled-tasks — partial (a8683eb)
- Has: scheduled tasks "tapowl advance (daily)" 03:23 UTC and "tapowl scout (weekly)"
  Mon 01:47 UTC (user approved; fresh session per run); prompts recorded in docs/SCHEDULED.md
- Open/issue: the test fire of advance got no repository access (push 403, no GitHub API);
  the scheduled task needs muskec06/tapowl added as its repository, which only the user can do
- Remaining: user adds the repository to both scheduled tasks; fire advance again; check
  its commit and CI; mark 07 done

### 06-advance-dry-run — done (59d8060)
- Has: games/spice-bazaar (sort) from ideas/0001 via registry next + ideas.py start; brief
  28/30 (fresh reviewer, one fix + re-review); stage greybox; REGISTRY updated
- Next step uses: docs/SCHEDULED.md prompts (advance, scout) as they are now
- Run: `python3 tools/stage.py spice-bazaar todo`
- Decision: GAME_STEPS brief: dump levels first, plan only what the generator makes; Godot
  setup line; the advance prompt itself needed no change
- Open/issue: sort levels add no new rule after level 4 (reviewers rate hook 4)

### 05-scout-dry-run — done (9f30c72)
- Has: ideas/0001-spice-bazaar (sort, 27), 0002-moving-day (block, 25), 0003-star-garden
  (merge, 25), 0004-paint-pots (sort, 27): each reviewed by a fresh agent, all pass check
- Next step uses: `registry.py next` → idea:0001-spice-bazaar.md; ideas.py start; GAME_STEPS brief
- Run: `python3 tools/ideas.py check`
- Decision: scout prompt now says templates to use, numbering, slug vs games/, delete failing
  ideas, no sources or market numbers in the repo (market data used only to pick moods)
- Open/issue: reviewers flagged sort crowding and generic titles; check does not test slug vs games/

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
