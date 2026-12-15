# Phase 5 / 07 — Merge template: scenes, art and template assets

**Goal:** A scaffolded merge game is playable on a phone with the kit's feel and passes
every gate a template can pass before a game theme exists.

**Tasks**
- Scenes menu, level, result on kit UI/Flow/Feel/Audio: tap one tile then a matching
  tile to merge (drag optional); the next-tile queue and the goal are always visible;
  moves left counter; undo, restart, hint (rewarded through the kit).
- Placeholder SVG art (tile levels with shape and number coding, not color alone), ui
  palette, items, design/style.json entry in template.json; EN and TR strings; tutorial
  on level 1.
- Bridge support for bots, ui_dump and onboarding; feel events (press, merge, invalid,
  goal made, win, fail, idle life).
- launch, input, onboarding, readability, i18n, assets gates pass on a scaffolded game.

**Done when:** a scaffolded merge game passes all gates up to stage content in CI; web
export plays level 1 with web_play; pushed.

**Out of scope:** a themed game (09), new kit modules.
