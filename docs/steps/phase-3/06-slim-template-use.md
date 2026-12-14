# Phase 3 / 06 — Slim export templates (use) and budgets

**Goal:** Web and Android exports use the slim templates and stay within budget.

**Tasks**
- export_web.py and export_android.py use the slim templates when pinned (stock as a
  fallback flag); every gate and the browser and emulator runs stay green.
- Compare sizes before/after (size.py); record in the step note and the game STATUS.
- Enforce the budgets from 04 in the size gate from stage verified (DECISIONS entry).

**Done when:** tide-pools passes all gates on the slim templates, the Pages demo and the
emulator smoke test are green and sizes are within budget; pushed.

**Out of scope:** asset compression (Phase 4).
