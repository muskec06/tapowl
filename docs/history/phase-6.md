# Phase 6 — history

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
| [07-scheduled-tasks](steps/phase-6/07-scheduled-tasks.md) | done | 4313778 |
| [08-automation-health](steps/phase-6/08-automation-health.md) | done | 81bb17a |
| [09-phase-7-plan](steps/phase-6/09-phase-7-plan.md) | done | 2cb3f78 |

## Handoff notes

### 01-idea-check — done (c774465)
- Has: tools/ideas.py (problems(name, text), check(paths), fields, template_of, idea_files,
  GAME_TEMPLATES); registry.list_ideas(root, skipped) leaves failing ideas out, `next`
  prints "skip idea <file>: ..." to stderr; CI tools job runs `ideas.py check`
- Next step uses: ideas.check/fields; review.py brief_hash/record pattern for the idea review
- Run: `python3 tools/ideas.py check`
- Decision: an idea's Template must be a built template (sort, block, merge); README updated

### 02-idea-review — done (6d5f034)
- Has: docs/idea-rubric.md (6 criteria, pass >= 22, none < 3, store_safety >= 4);
  tools/ideas.py review_line/record/review_problems/idea_hash; check() now needs a
  passing, current "- Review:" line; README and SCHEDULED scout prompt name the review
- Next step uses: ideas.check(paths), ideas.fields/template_of/slug_of, newgame.py, registry.build
- Run: `python3 tools/ideas.py review ideas/<file> record '<json>'`
- Decision: D-050 idea review gates the queue

### 03-idea-to-game — done (8b3fd1d)
- Has: tools/ideas.py start(path, root, force, today), resolve("idea:<file>"), title_of;
  registry.blocked_template(games) (D-016, shared with pick_next); game gets
  design/idea.md, idea file deleted, REGISTRY rebuilt; advance prompt and README updated
- Next step uses: stage.py (STAGE_GATES via verify), docs/steps/phase-5/08a..09f for the runbook
- Run: `python3 tools/ideas.py start idea:<file> [--force]`

### 04-stage-runbook — done (f6bfbcb)
- Has: docs/GAME_STEPS.md (brief..demo sections, pitfalls); tools/stage.py checklist(stage),
  todo(id, root, run_gates, out) and `stage.py <id> todo [--no-gates]`; advance prompt and
  CLAUDE.md reading order name the runbook; interim report docs/reports/2026-12-18-phase-6-interim.md
- Next step uses: docs/SCHEDULED.md scout prompt, docs/idea-rubric.md, ideas.py review/check
- Run: `python3 tools/stage.py <id> todo`

### 05-scout-dry-run — done (9f30c72)
- Has: ideas/0001-spice-bazaar (sort, 27), 0002-moving-day (block, 25), 0003-star-garden
  (merge, 25), 0004-paint-pots (sort, 27): each reviewed by a fresh agent, all pass check
- Next step uses: `registry.py next` → idea:0001-spice-bazaar.md; ideas.py start; GAME_STEPS brief
- Run: `python3 tools/ideas.py check`
- Decision: scout prompt now says templates to use, numbering, slug vs games/, delete failing
  ideas, no sources or market numbers in the repo (market data used only to pick moods)
- Open/issue: reviewers flagged sort crowding and generic titles; check does not test slug vs games/

### 06-advance-dry-run — done (59d8060)
- Has: games/spice-bazaar (sort) from ideas/0001 via registry next + ideas.py start; brief
  28/30 (fresh reviewer, one fix + re-review); stage greybox; REGISTRY updated
- Next step uses: docs/SCHEDULED.md prompts (advance, scout) as they are now
- Run: `python3 tools/stage.py spice-bazaar todo`
- Decision: GAME_STEPS brief: dump levels first, plan only what the generator makes; Godot
  setup line; the advance prompt itself needed no change
- Open/issue: sort levels add no new rule after level 4 (reviewers rate hook 4)

### 07-scheduled-tasks — done (4313778)
- Has: scheduled tasks "tapowl advance (daily)" 03:23 UTC and "tapowl scout (weekly)"
  Mon 01:47 UTC (user approved; fresh session per run, repository muskec06/tapowl attached
  by the user); prompts in docs/SCHEDULED.md
- Proof: hand-fired advance pushed 4313778 (spice-bazaar greybox → content), CI green
- Next step uses: git log of scheduled commits, gh api actions runs (read-only)
- Decision: a scheduled task gets its repository in the task settings (only the user can set it)

### 08-automation-health — done (81bb17a)
- Has: tools/health.py (classify(commit), git_commits, stage_changes, gh_runs,
  report(commits, runs, advanced, queue, next, now) -> (lines, ok)); exit 1 on red main or
  no game step for 3 days while work waits; tests in tools/test_health.py
- Scheduled prompts (SCHEDULED.md and both tasks) run health.py first and end commits with
  `Scheduled-Task: advance|scout`; nightly Android fired 2026-12-18 and builds verified+ only
- Run: `python3 tools/health.py [--offline]`

### 09-phase-7-plan — done (2cb3f78)
- Has: docs/steps/phase-7/01..09 (release plan, Android plugins, UMP consent, AdMob and
  Play Billing providers, signing, privacy, closed test, Phase 8 plan); Phase 6 table in
  docs/history/phase-6.md; docs/reports/2026-12-18-phase-6-final.md
- Next step uses: PROJECT.md §4 (release stage) and §8; D-008, D-010, D-026; tools/stage.py
- Run: `python3 tools/progress.py`
- Open/issue: 01 asks the user for the release candidate and existing accounts
