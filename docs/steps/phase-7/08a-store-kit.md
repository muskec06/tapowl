# Phase 7 / 08a — Store kit (no account needed)

**Goal:** Everything Play Console asks for exists in the repo before the user opens the
account, so 08b is typing and uploading only.

**Tasks**
- The candidate's own app icon (hand-written SVG) replaces the template placeholder.
- A feature graphic (1024x500, hand-written SVG) and `store.py <id> graphics` rendering
  the 512 icon and the feature graphic to PNG; the store gate checks size, alpha and
  that the PNGs match their sources.
- `tools/playconsole.py <id>` writes store/console.md: app details, listing per language,
  graphics, policy URL, content rating, target audience, data safety, products and the
  closed test steps; the store gate and CI fail when it is out of date.

**Done when:** patchwork has icon, feature graphic and console.md; gates and CI green;
pushed.

**Done (2026-12-20):** icon.svg + store/feature.svg, store.py graphics, playconsole.py,
checks in the store gate and `privacy.py check` (CI).

**Out of scope:** any console action (08b); other games' icons.
