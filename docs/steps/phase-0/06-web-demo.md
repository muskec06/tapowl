# Phase 0 / 06 — Web demo

**Goal:** A game can be exported for the web and looked at in a browser, here and on Pages.

**Tasks**
- Extend tools/setup_godot.sh to fetch the pinned Web export template on request.
- `tools/export_web.py <id>`: headless Web export (single-threaded, Compatibility) into
  a build directory outside the repo; reports output size; fails on script parse errors
  found in the log even when Godot exits zero.
- `tools/shot.py <id>`: serves the export locally and saves a screenshot at 390x844
  with a headless browser, so a session can look at the game.
- Workflow `web.yml`: on push to main, export games at stage "demo" or later (and a
  fixture game so the workflow is testable now) and publish to GitHub Pages with a
  simple index page generated from the registry.
- Note in the handoff what the user must enable once (Pages source = GitHub Actions).

**Done when:** local export and screenshot work for a scaffolded `blank` game; workflow
green or blocked only by the Pages setting, which is then reported to the user; pushed.

**Out of scope:** Android export, custom slim templates, real games.
