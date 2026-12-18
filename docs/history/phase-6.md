# Phase 6 — handoff history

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
