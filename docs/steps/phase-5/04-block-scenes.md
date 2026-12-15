# Phase 5 / 04 — Block template: scenes, art and template assets

**Goal:** A scaffolded block game is playable on a phone with the kit's feel and passes
every gate a template can pass before a game theme exists.

**Tasks**
- Scenes menu, level, result on kit UI/Flow/Feel/Audio: tap a piece in the tray, tap a
  board cell to place it (drag optional), tap a placed piece to pick it up; rotate button
  only when the level allows it; undo, restart, hint (rewarded through the kit).
- Placeholder SVG art (board cell, piece blocks with shape coding), ui palette, items,
  design/style.json entry in template.json; EN and TR strings; tutorial on level 1.
- Bridge support: bots, ui_dump and onboarding work through the rules contract; feel
  events (press, place, invalid, line/board complete, win, fail, idle life).
- launch, input, onboarding, readability, i18n, assets gates pass on a scaffolded game.

**Done when:** a scaffolded block game passes all gates up to stage content in CI; web
export plays level 1 with web_play; pushed.

**Out of scope:** a themed game (08), new kit modules.
