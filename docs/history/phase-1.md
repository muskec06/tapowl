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

### 03-kit-feel — done (8c42de8)
- Has: kit/feel/feel.gd (Feel: tween presets, hit_stop, screen_shake, particles, haptic),
  kit/feel/preview.tscn, kit/tests/test_feel.gd; TapButton fires a light haptic; blank uses
  pop/burst/shake/confetti/slide_in; kit 0.4.0
- Next step uses: Feel autoload order Save, UI, Feel, Flow (kit/autoloads.json); add Audio before Flow
- Run: set main_scene to res://addons/tapowl_kit/feel/preview.tscn in a temp game, export, shot.py
- Decision: CPUParticles2D only (safe in Compatibility and web); no textures yet (squares)

### 04-kit-audio — done (9ada060)
- Has: kit/audio/audio.gd (Audio), kit/audio/synth.gd (generated blips), kit/audio/sounds.json,
  kit/tests/test_audio.gd; template.json "assets" merged into assets.json by newgame;
  blank: pop/success/fail sounds, sound toggle in menu; kit 0.5.0
- Next step uses: kit strings (Sound on/off, OK…) still live in blank .po; move to kit/i18n
- Run: python3 -m unittest discover -s tools -q (TAPOWL_REQUIRE_GODOT=1 for kit tests)
- Open/issue: web audio checked only as "AudioContext running, no errors" (cannot listen here)
