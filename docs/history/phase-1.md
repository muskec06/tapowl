# Phase 1 — older handoff notes

### 01-kit-flow-save — done (5e74025)
- Has: kit/save/save.gd (Save), kit/flow/flow.gd (Flow), kit/flow/boot.tscn (main scene),
  kit/autoloads.json + kit_sync `ensure_autoloads()`, kit/tests/ (run by tools/test_kit.py),
  blank screens menu/level/result; kit 0.2.0
- Next step uses: screens built in code under templates/blank/project/scenes/; theme goes in kit/ui
- Run: python3 -m unittest discover -s tools -q (with TAPOWL_REQUIRE_GODOT=1 for kit tests)
- Decision: D-023 kit autoloads via autoloads.json; launch gate = --fixed-fps 60, 120 frames

### 02-kit-ui-theme — done (aa39746)
- Has: kit/ui/ui.gd (UI: `px`, `min_touch`, `font_size()`, `color()`, `button()`, `popup()`,
  `toast()`, `screen_root()`), kit/ui/safe_area.gd, kit/ui/tap_button.gd, kit/ui/palette.json,
  templates/blank/project/ui/palette.json; blank screens use UI; kit 0.3.0
- Next step uses: TapButton tween is the only motion so far; feel presets go in kit/feel
- Run: python3 tools/shot.py <id> (after export_web) to check screens by eye
- Decision: D-024 sizes in CSS px at a 390-wide reference phone; palette as data per game
- Open/issue: default Godot font only; a licensed font comes with Phase 4 assets
