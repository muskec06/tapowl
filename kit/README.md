# kit

Shared Godot addon used by every game: flow, save, ui, feel, audio, i18n, and the
ads / iap / analytics / consent interfaces. It is vendored into a game at scaffold time
(`project/addons/tapowl_kit/`) with a pinned version (D-004).

Module list: docs/PROJECT.md section 6. Version in `kit/VERSION` (bump on every kit change;
`tapowl_kit.gd` VERSION must match). Autoloads are listed in `kit/autoloads.json` and written
into each game's project.godot by `tools/kit_sync.py`. Kit tests live in `kit/tests/` and run
inside a scaffolded game (tools/test_kit.py).

## Modules

- `save/save.gd` (autoload `Save`): `data` with version, settings, progress; `load_data()`
  returns new|loaded|migrated|corrupt; `save_data()` writes atomically; `migrations` maps
  from-version → Callable; `record_level(level, stars)`, `setting()`, `set_setting()`.
- `flow/flow.gd` (autoload `Flow`): `await goto(screen, params)` with fade; screens are
  `res://scenes/<name>.tscn` (menu, level, result; pause optional) and read `Flow.params`
  in `_ready`; `back()`, `pause(on)`. Prints `FLOW <screen>` in editor builds (launch gate).
  Android back button: `go_back()` per `back_action()` (menu quits, paused resumes,
  level/result go to menu, other screens go back); prints `TAPOWL back <action>`.
  `dry_run = true` records `requests` ({screen, params}; back = "<back>") instead of moving.
- `flow/boot.tscn`: every game's main scene; goes to `menu`.
- `ui/ui.gd` (autoload `UI`): theme from `ui/palette.json` (kit default, overridden by the
  game's `res://ui/palette.json`; keys background, surface, primary, on_primary, text,
  text_muted, accent, danger) applied to the root window. Scale: `px` = viewport units per
  CSS px on a 390-wide phone; `font_size(small|body|large|title)` (body = 16 css px minimum),
  `min_touch` = 48 dp. Helpers: `screen_root(control)` (SafeArea + centered VBox),
  `label()`, `button(text, callable)` (press feedback), `popup()`, `toast()`.
  Font: `ui/fonts/nunito.ttf` (Nunito 700, OFL-1.1, subset to EN/TR glyphs; record in
  `ui/fonts/fonts.json`, rebuild with `tools/font.py build`) is the theme default and
  `ThemeDB.fallback_font`; the i18n gate fails when a translation uses a glyph it lacks.
- `feel/feel.gd` (autoload `Feel`): `pop/squash/slide_in/shake/bounce(node)` → Tween or
  null under reduce motion; idle life `drift(node, offset)` / `breathe(node, amount)` (looping
  tweens, null under reduce motion); `hit_stop(s)`, `screen_shake(trauma)`; `particles(sparkle|burst|
  confetti, parent, at)` (CPUParticles2D, palette colors, self-freeing); `haptic(light|medium|
  heavy)` on Android/iOS only, honoring the haptics setting. Preview: `feel/preview.tscn`.
- `audio/audio.gd` (autoload `Audio`): Music and SFX buses; `play(name, pitch_jitter)` from an
  8-player pool; `play_music(name, fade)` crossfade; `set_sound_enabled/set_music_enabled`
  (saved). Names resolve via `audio/sounds.json` overlaid by `res://audio/sounds.json`;
  `synth:<preset>` = tone generated in code (`audio/synth.gd`); game files are `res://` OGG
  (made by tools/asset_add.py / tools/audio.py; music loops). A game file that cannot load
  falls back to the kit default (`kit_table`); missing names/files warn once.
  On the web, audio starts after the first input. TapButton plays `tap`.
- `i18n/i18n.gd` (autoload `I18n`): loads kit strings (`i18n/*.po`, keys `KIT_*`);
  locale = saved, else OS language if supported, else en; `set_locale()` saves and calls
  `Flow.reload()`; `next_locale()`, `plural(key, n)` (key_ONE/key_OTHER with `{n}`), `number(n)`.
- `flow/screens/settings.tscn`: default settings screen (sound, music, vibration, motion,
  language, licenses, back); `licenses.tscn`: third-party notices (`legal/notices.json`
  plus the engine's own list); `age.tscn`: the one-time age question of builds with real
  ads (D-067); Flow uses kit screens when `res://scenes/<name>.tscn` is missing.
- `bridge/i18n_measure.gd`: builds each screen per locale at 390x844 and prints OVERFLOW
  lines (used by the i18n gate).
- `money/` (D-008, fake providers until Phase 7; each autoload has a swappable `provider`):
  - `Ads`: game code calls only `offer_rewarded(parent, placement, on_reward)` (asks first)
    and `await on_level_end(level)`; rules from `res://monetization.json` (written from
    game.json by kit_sync): interstitial from level ≥ 5 / first_level, every `every_levels`,
    never for payers, not in the first 180 s of the first session; consent before any ad.
    Provider: AdMob (`money/admob_provider.gd`, plugin singletons, unit IDs from project
    settings `tapowl/ads/*_unit`, Google test IDs by default) on store candidates, else
    `FakeAds`. `demo_mode()` (fake provider outside the editor: web demo, other games):
    rewarded placements are free without a popup and no interstitial runs (D-051).
    Providers have `is_ready(kind)`, `await prepare(kind, tree)`, `await show(...)`: ads
    load once consent allows; a level end skips an ad that is not loaded, a rewarded
    offer waits in a popup with Cancel and tells the player when no video came (D-063).
  - `Iap`: `products`, `await buy(id)` (true when owned now; `last_result` purchased,
    pending, cancelled, owned or error), `await restore()`, `owns(id)`, `is_payer()`,
    `store_available()`, `price_text(id)`, signals `purchased(id)`, `pending(id)`,
    `prices_changed` (`price_text` is "" until Play has answered).
    Provider: Play Billing (`money/play_billing_provider.gd`, plugin singleton,
    acknowledges purchases, restores at start) on store candidates, else `FakeIap`
    (scripted `queue`, `store_owned`). Settings offer "Remove ads" and "Restore
    purchases" when a store is available (not in web demos). `Analytics`: `event()`, `level_start()`, `level_end()`.
    `Consent`: `needs_age()`, `set_age("under_18"|"adult")`, `is_under_age()` (real provider
    only; under 18: no consent form, under-age ad requests); `await gather()` once per session (boot starts it; UMP form when
    required), `can_request_ads()`, `privacy_options_required()` (settings shows "Privacy
    options"), `await open_privacy_options()`, `state`. Ads refuses every request until
    consent allows it. Provider: UMP (`money/ump_provider.gd`) when the AdMob plugin's
    Android singletons exist (store candidates), else the scripted `FakeConsent`.
- `bridge/ads_replay.gd`: 30-level first-session replay printing the ad history (monetization gate).
- `ui/safe_area.gd`: MarginContainer from `DisplayServer.get_display_safe_area()`.

## Rules contract (D-002)

Every game's rules live in `project/rules/rules.gd`: a script that extends RefCounted
and is created with `new()` without arguments. State is a plain Dictionary; functions
never mutate their input and never touch nodes, time or global randomness.

| Function | Returns |
| --- | --- |
| `new_game(seed: int, level: int)` | initial state; same seed and level give the same state |
| `legal_actions(state)` | Array of actions; empty when the game is over |
| `apply(state, action)` | new state; an illegal action returns an unchanged copy |
| `is_done(state)` | true when won or lost |
| `result(state)` | `{"won": bool, "steps": int, "score": int}` |
| `hint(state)` (optional) | a good action or null; used by the greedy bot |

## Bridge (headless hooks)

- `bridge/runner.gd`: plays N episodes with a bot and prints
  `PLAYTEST {"bot","episodes","wins","avg_steps","timeouts","trace"}`. Episode i uses seed
  `seed + i`; an episode that hits max steps is a timeout and counts as no win. `trace` hashes
  every state seen (JSON), so the rules gate can tell two runs apart even when the totals match.
- `bridge/bots.gd`: `random`, `idle` (never acts), `greedy` (uses `hint`, else the first action).
- `bridge/ui_dump.gd`: per screen and locale at 390x844 prints `UI {json}` (visible controls: rect in
  css px, text, font px, fg/bg colors, interactive) and, pressing each button with `Flow.dry_run`,
  `LINKS {screen, targets}` (input and readability gates).
- `bridge/onboarding.gd`: presses only `level.onboarding_target()` on level 1 until the screen asks
  for the result; prints `ONBOARDING {finished, won, presses, reason}` (onboarding gate).
  Level screens implement `onboarding_target() -> Control` (null when no hint is shown).
- Driven by `python3 tools/playtest.py <id> --bot <name> [--episodes N]`.
- `bridge/levels_dump.gd`: `LEVEL {json}` per generated level for `tools/levels.py <id> --dump N`; the row
  is the generator's `summary(level, generated)` or else its scalar params and generated values.
