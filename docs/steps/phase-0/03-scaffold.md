# Phase 0 / 03 — Scaffold

**Goal:** One command creates a new game folder that opens in Godot.

**Tasks**
- `tools/newgame.py <id> --title --template <name>`: creates games/<id>/ with
  game.json, STATUS.md (stage table + empty handoff section), design/, project/
  (project.godot, export presets for Web and Android, rules/, scenes/, i18n/), tests/,
  store/, assets.json; refuses ids that are not lowercase slugs or already exist.
- A minimal built-in template `blank` under templates/blank/ (one scene, one rules
  file, one rules test) so the scaffold is testable before the sort template exists.
- Vendoring: copy kit/ into project/addons/tapowl_kit/ and record the kit version in
  game.json (kit is still nearly empty; the mechanism is what matters). `tools/kit_sync.py`
  re-copies and reports changed files.
- Test: scaffold into a temp directory, validate the manifest, run the project headless.

**Done when:** tests green locally and in Actions; pushed. No game is committed under games/.

**Out of scope:** real kit modules, sort template, gates.
