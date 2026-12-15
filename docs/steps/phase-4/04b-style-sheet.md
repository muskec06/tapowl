# Phase 4 / 04b — Style sheet and palette contrast

**Goal:** Each game's art follows one written style, and colors are checked against it.

**Tasks**
- Style sheet per game: design/style.json (palette roles from the kit palette plus the
  game's own colors, stroke widths, corner radius, art notes); scaffold writes a default.
- authored-svg provider reads it: colors in a new SVG must come from the style palette
  (or be listed as exceptions); asset_add reports off-palette colors.
- Contrast check: item and icon colors against the backgrounds they sit on (WCAG ratio
  from the kit UI contrast helper); part of the assets gate from stage polish.
- tide-pools: style.json written from its current art; gate passes.

**Done when:** tide-pools has design/style.json, its SVGs pass the palette and contrast
checks, gates green; pushed.

**Out of scope:** generated raster art (06).
