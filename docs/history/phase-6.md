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
