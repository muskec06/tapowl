# Phase 6 — handoff history

### 01-idea-check — done (c774465)
- Has: tools/ideas.py (problems(name, text), check(paths), fields, template_of, idea_files,
  GAME_TEMPLATES); registry.list_ideas(root, skipped) leaves failing ideas out, `next`
  prints "skip idea <file>: ..." to stderr; CI tools job runs `ideas.py check`
- Next step uses: ideas.check/fields; review.py brief_hash/record pattern for the idea review
- Run: `python3 tools/ideas.py check`
- Decision: an idea's Template must be a built template (sort, block, merge); README updated
