# Phase 1 / 10 — Gates: input, onboarding, readability

**Goal:** The three UI gates run headless against kit screens and the sort template.

**Tasks**
- kit bridge: dump the scene tree of a screen (visible Controls, rects, text, font size)
  at 390x844 as JSON.
- input: every interactive Control is at least 48x48 dp and reachable; no screen in the
  flow is a dead end (each has a way forward or back).
- onboarding: a bot that only presses the control the on-screen hint points at finishes
  level 1.
- readability: text ≥ minimum size, contrast ratio ≥ 4.5 for body text, nothing
  outside the safe area.
- Add the gates to verify.STAGE_GATES (polish and later); failing case per gate in tests.

**Done when:** gates pass on a scaffolded sort game and fail on the test cases; pushed.

**Out of scope:** feel checklist review, store screenshots.
