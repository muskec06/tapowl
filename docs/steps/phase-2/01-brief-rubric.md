# Phase 2 / 01 — Brief template, reviewer rubric and stage tool

**Goal:** A game can leave the brief stage only with a written brief scored by an
independent reviewer, and stages advance through one tool.

**Tasks**
- tools/scaffold/design/brief.md template: pitch, core loop, theme (original), level
  plan, feel notes, monetization placements, risks; at most 60 lines.
- docs/rubric.md: 5–7 criteria scored 1–5 (clarity, originality of theme, fit to
  template, retention hook, monetization fit, scope); pass threshold.
- tools/review.py: validates design/review.json (scores, reviewer note, brief hash) and
  checks the score against the threshold and that the brief has not changed since review;
  a `brief` gate in verify for the brief stage.
- Reviewer = a fresh subagent that receives only the rubric and the brief.
- tools/stage.py `<id> advance`: runs verify --stage for the current stage, bumps
  game.json stage/updated, regenerates games/REGISTRY.md; refuses when a gate fails.
- Tests for review.py and stage.py (pass and fail cases).

**Done when:** a fixture game advances brief → greybox only with a passing review; pushed.

**Out of scope:** creating the first game.
