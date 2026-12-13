# Phase 1 / 02 — Kit: UI theme and safe area

**Goal:** Readable, touch-sized UI on a 390x844 phone by default.

**Tasks**
- ui: a Theme resource built from a small palette (per-game colors in a data file),
  font sizes from a scale (min 16 px body at 390 width), buttons at least 48x48 dp.
- SafeArea container that respects `DisplayServer.get_display_safe_area()` and
  stretch settings; works in the web export.
- Button with press feedback (scale + color), Popup with a dim backdrop, Toast.
- Blank template uses the theme; web screenshot via tools/shot.py checked by eye.

**Done when:** tests green; blank web screenshot shows themed, legible UI; pushed.

**Out of scope:** tweens beyond button feedback, audio, readability gate (step 10).
