# Phase 4 / 05 — Licensed font

**Goal:** Games use a bundled font with a known license that covers every shipped locale.

**Tasks**
- Pick one OFL-1.1 font family (rounded, readable at small sizes); record source URL,
  license and checksum in kit assets; keep the OFL text next to the font files.
- Subset to the glyphs of the shipped locales (EN, TR at least) with a pinned tool;
  a check fails when a translation uses a glyph the font lacks.
- Kit UI theme uses the font; i18n and readability gates stay green; size impact noted.
- Decision line in DECISIONS.md (font, license, subsetting).

**Done when:** tide-pools renders with the bundled font in web and Android, gates green;
pushed.

**Out of scope:** per-game display fonts (later, through the provider interface).
