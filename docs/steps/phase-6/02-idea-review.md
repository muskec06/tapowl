# Phase 6 / 02 — Idea reviewer rubric

**Goal:** An idea enters the queue only after an independent review, like briefs
(review.py) and feel (feel.py), so scheduled runs do not fill the queue with weak ideas.

**Tasks**
- docs/idea-rubric.md: a fresh reviewer agent gets only the rubric and one idea file;
  criteria (originality of theme, template fit, hook, monetization fit, scope, store
  safety: no brand, character or game names), scores 1-5, pass threshold, JSON answer.
- tools/ideas.py `review <file> record '<json>'`: checks the answer, writes
  `- Review: <total>/30 <date>` into the idea file (bound to its text hash like
  review.py); `check` reports an unreviewed or failed idea; registry.py next takes only
  passed ideas.
- Tests for record, threshold, stale review after an edit.

**Done when:** tool tests green; README and SCHEDULED.md scout prompt name the review; pushed.

**Out of scope:** running scout (05); the brief rubric (docs/rubric.md stays as is).
