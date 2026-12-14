# Phase 2 / 05 — Feel checklist

**Goal:** The polish stage has a concrete, recorded feel review next to the gates.

**Tasks**
- docs/feel-checklist.md: 10–15 yes/no items (press feedback on every control, move
  animation, completion burst, win celebration, fail feedback, sound on key events,
  haptics, reduce-motion respected, no idle screen without motion, readable at a glance).
- tools/feel.py `<id>`: exports web, runs tests/web_plan.gd via web_play, saves
  screenshots, and writes design/feel.json (item → yes/no + note) from a reviewer
  subagent that sees the checklist and the screenshots only.
- A `feel` gate: design/feel.json complete, all required items yes, newer than the last
  change under project/; added to STAGE_GATES for polish and later.
- Tests with a passing and a failing feel.json.

**Done when:** feel gate passes on a scaffolded sort game with a recorded review and fails
on a missing item; pushed.

**Out of scope:** changing the first game.
