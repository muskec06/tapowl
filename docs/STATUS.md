# Status

Each session runs the first "pending" or "partial" step in the table below.
Rules: CLAUDE.md → "Session order".

**Next step:** phase-1/05-kit-i18n
**Report counter:** 0 completed steps (interim report at 4; phase report at phase end)
**Last report:** docs/reports/2026-12-14-phase-1-interim.md
**Completed phases:** 0 (table in docs/history/phase-0.md)

## Phases

| Phase | Name | Status |
| --- | --- | --- |
| 0 | Foundation (toolchain, manifest, scaffold, bots, gates v0, web demo) | done |
| 1 | Kit and first template (sort puzzle) | active |
| 2 | First game end to end | pending |
| 3 | Android (build, emulator, size) | pending |
| 4 | Asset pipeline (audio, generated art) | pending |
| 5 | More templates (block, merge) | pending |
| 6 | Automation (idea queue, scheduled tasks) | pending |
| 7 | Release (ads, billing, consent, closed test) | pending |
| 8 | Scale (further templates, tuning, iOS) | pending |

## Phase 1 — Kit and first template

| Step | Status | Commit |
| --- | --- | --- |
| [01-kit-flow-save](steps/phase-1/01-kit-flow-save.md) | done | 5e74025 |
| [02-kit-ui-theme](steps/phase-1/02-kit-ui-theme.md) | done | aa39746 |
| [03-kit-feel](steps/phase-1/03-kit-feel.md) | done | 8c42de8 |
| [04-kit-audio](steps/phase-1/04-kit-audio.md) | done | 9ada060 |
| [05-kit-i18n](steps/phase-1/05-kit-i18n.md) | pending | |
| [06-kit-monetization](steps/phase-1/06-kit-monetization.md) | pending | |
| [07-sort-rules-solver](steps/phase-1/07-sort-rules-solver.md) | pending | |
| [08-sort-generator](steps/phase-1/08-sort-generator.md) | pending | |
| [09-sort-scenes](steps/phase-1/09-sort-scenes.md) | pending | |
| [10-gates-ui](steps/phase-1/10-gates-ui.md) | pending | |
| [11-phase-2-plan](steps/phase-1/11-phase-2-plan.md) | pending | |

## Latest handoff notes

### 04-kit-audio — done (9ada060)
- Has: kit/audio/audio.gd (Audio), kit/audio/synth.gd (generated blips), kit/audio/sounds.json,
  kit/tests/test_audio.gd; template.json "assets" merged into assets.json by newgame;
  blank: pop/success/fail sounds, sound toggle in menu; kit 0.5.0
- Next step uses: kit strings (Sound on/off, OK…) still live in blank .po; move to kit/i18n
- Run: python3 -m unittest discover -s tools -q (TAPOWL_REQUIRE_GODOT=1 for kit tests)
- Open/issue: web audio checked only as "AudioContext running, no errors" (cannot listen here)

### 03-kit-feel — done (8c42de8)
- Has: kit/feel/feel.gd (Feel: tween presets, hit_stop, screen_shake, particles, haptic),
  kit/feel/preview.tscn, kit/tests/test_feel.gd; TapButton fires a light haptic; blank uses
  pop/burst/shake/confetti/slide_in; kit 0.4.0
- Next step uses: Feel autoload order Save, UI, Feel, Flow (kit/autoloads.json); add Audio before Flow
- Run: set main_scene to res://addons/tapowl_kit/feel/preview.tscn in a temp game, export, shot.py
- Decision: CPUParticles2D only (safe in Compatibility and web); no textures yet (squares)

### 02-kit-ui-theme — done (aa39746)
- Has: kit/ui/ui.gd (UI: `px`, `min_touch`, `font_size()`, `color()`, `button()`, `popup()`,
  `toast()`, `screen_root()`), kit/ui/safe_area.gd, kit/ui/tap_button.gd, kit/ui/palette.json,
  templates/blank/project/ui/palette.json; blank screens use UI; kit 0.3.0
- Next step uses: TapButton tween is the only motion so far; feel presets go in kit/feel
- Run: python3 tools/shot.py <id> (after export_web) to check screens by eye
- Decision: D-024 sizes in CSS px at a 390-wide reference phone; palette as data per game
- Open/issue: default Godot font only; a licensed font comes with Phase 4 assets

## Tried and dropped

- Android emulator inside the session container: no KVM, too slow. Emulator runs only
  in GitHub Actions (D-005).
