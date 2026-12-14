# Phase 2 / 07 — Store text, screenshots and export size

**Goal:** A verified game carries its store listing draft and meets the export budget.

**Tasks**
- games/<id>/store/listing.json: title (≤30), short description (≤80), full description
  (≤4000) in EN and TR; template in tools/scaffold/store/.
- tools/store.py `<id> shots`: web export + web_play plan at 1080x1920-equivalent
  (390x844 at scale), 4–6 screenshots of menu, level start, mid-level, win; saved as
  compressed PNG/WebP under games/<id>/store/ within the 5 MB game budget (D-014).
- A `store` gate: listing complete in all locales and within limits, screenshots present
  and sized; web export size measured and recorded in game STATUS (budget noted, not
  enforced until Phase 3 slims the template).
- STAGE_GATES: store required from verified on.

**Done when:** store gate passes on a fixture with a listing and fails on a too-long title;
pushed.

**Out of scope:** uploading to a store, Android export (Phase 3).
