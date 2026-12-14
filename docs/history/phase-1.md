# Phase 1 — history

## Phase 1 — Kit and first template

| Step | Status | Commit |
| --- | --- | --- |
| [01-kit-flow-save](../steps/phase-1/01-kit-flow-save.md) | done | 5e74025 |
| [02-kit-ui-theme](../steps/phase-1/02-kit-ui-theme.md) | done | aa39746 |
| [03-kit-feel](../steps/phase-1/03-kit-feel.md) | done | 8c42de8 |
| [04-kit-audio](../steps/phase-1/04-kit-audio.md) | done | 9ada060 |
| [05-kit-i18n](../steps/phase-1/05-kit-i18n.md) | done | 30294f4 |
| [06-kit-monetization](../steps/phase-1/06-kit-monetization.md) | done | e8dab89 |
| [07-sort-rules-solver](../steps/phase-1/07-sort-rules-solver.md) | done | e9c7dd6 |
| [08-sort-generator](../steps/phase-1/08-sort-generator.md) | done | facd391 |
| [09-sort-scenes](../steps/phase-1/09-sort-scenes.md) | done | 924c2a2 |
| [10-gates-ui](../steps/phase-1/10-gates-ui.md) | done | fe030f6 |
| [11-phase-2-plan](../steps/phase-1/11-phase-2-plan.md) | done | 66472da |

## Handoff notes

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

### 05-kit-i18n — done (30294f4)
- Has: kit/i18n/i18n.gd (I18n), kit/i18n/{en,tr}.po (KIT_* keys), kit settings screen with
  Flow kit-screen fallback and `Flow.reload()`, kit/bridge/i18n_measure.gd; i18n gate checks
  placeholders and 390x844 layout; toast label no longer wraps (bug found by the gate); kit 0.6.0
- Next step uses: kit screens dir for any kit-provided popup/screen; KIT_ keys for kit text
- Run: python3 tools/verify.py <id> --only i18n
- Decision: D-025 KIT_ key prefix; layout check by building screens per locale headless

### 06-kit-monetization — done (e8dab89)
- Has: kit/money/{ads,iap,analytics,consent,fake_providers}.gd (autoloads Consent, Analytics,
  Iap, Ads), kit/bridge/ads_replay.gd, kit_sync writes project/monetization.json; gate
  `monetization` (static scan, config sync, replay rules) in content+ stages; blank Hint button
  offers a rewarded video; Save gains stats/purchases/consent; kit 0.7.0
- Next step uses: sort template must call Ads.offer_rewarded / on_level_end only
- Run: python3 tools/verify.py <id> --only monetization
- Decision: D-026 opt-in by construction (offer_rewarded popup); rules re-checked in Python

### 07-sort-rules-solver — done (e9c7dd6)
- Has: templates/sort/project/rules/{rules.gd (Vector2i(from,to) moves, undo, unlock,
  visible_items, hint), solver.gd (weighted A*, canonical keys, node budget), levels.gd (5 hand-made)};
  greybox level scene (tubes as buttons); template.json; tools/test_sort.py
- Next step uses: Solver.solve(state, budget) -> {solved, moves, nodes, reason}; levels.gd LEVELS format
- Run: cd tools && python3 -m unittest -q test_sort
- Decision: sort random_max_win 1.0 for now (random rarely loses with 2 empty tubes); 08 must
  measure difficulty from solver steps/dead ends instead; hint = solver path, not always shortest

### 08-sort-generator — done (facd391)
- Has: templates/sort/project/rules/generator.gd (CURVE, band_start, generate(level) cached,
  deal, trivial, branching); rules.from_spec(spec, seed); levels.gd now solver fixtures;
  kit/bridge/levels_dump.gd + tools/levels.py (dump, table); sort playtest levels 30; kit 0.8.0
- Next step uses: rules.new_game/apply/undo/hint/visible_items/move_amount for the scenes
- Run: python3 tools/levels.py <id> --dump 30 (table in games/<id>/build/logs/)
- Decision: D-027; tubes dealt from a shuffled solved set (not reverse moves): same shape
  every time, solver proves it anyway; 30 levels: 3→7 colors, steps 7→25, all in band

### 09-sort-scenes — done (924c2a2)
- Has: sort scenes/level.gd (tubes from state, tap select/move, undo 3 free then rewarded,
  restart, hint = rewarded selection), result.gd (stars); art/*.svg (item, 8 shapes, tube,
  star) in assets.json; ui/items.json colors; rules.result stars vs par, complete_tubes
- Next step uses: tools/web_play.py <id> (game's tests/web_plan.gd prints PLAN taps/shots)
- Run: python3 tools/web_play.py <id> --scale 2 (shots in games/<id>/build/logs/web_play)
- Decision: one shape per color for color-blind play; browser run checked locally only
  (level 1 solved in 7 taps pairs, 3 stars, no console errors); not in CI yet

### 10-gates-ui — done (fe030f6)
- Has: kit/bridge/ui_dump.gd (UI/LINKS lines), kit/bridge/onboarding.gd, Flow.dry_run/requests;
  verify gates input, onboarding, readability (input_problems, readability_problems, contrast)
  in STAGE_GATES polish+; level screens of blank and sort gain a Menu button and
  onboarding_target() (sort: arrow pointer + TUTORIAL text on level 1); kit 0.9.0
- Next step uses: verify --stage polish now needs all 10 gates
- Run: python3 tools/verify.py <id> --only input,onboarding,readability
- Decision: D-028; minimum text 14 css px (caption role), body stays 16 (D-024)

### 11-phase-2-plan — done (66472da)
- Has: docs/steps/phase-2/01..10 (platform: brief-rubric, feel-checklist, store-assets,
  phase-3-plan; game steps: brief, greybox, content, polish, verified, demo); Phase 1 table
  and notes 01–08 in docs/history/phase-1.md; Phase 1 final report
- Next step uses: verify.STAGE_GATES, tools/registry.py next, tools/newgame.py, web_play
- Decision: first game's theme/title is product direction → step 02 asks the user
- Open/issue: steps 08–10 had truncated docs/history/phase-1.md (open 'w' before read); rebuilt from git
