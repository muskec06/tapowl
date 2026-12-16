# templates

Genre templates. A template carries the rules, scenes and gates setup for one kind of
game; theme and art are chosen separately per game (D-016).

Built: `blank` (pipeline tests only), `sort` (Phase 1), `block` (Phase 5, fill the board
with polyominoes; D-047), `merge` (Phase 5, merge equal neighbor tiles toward goal tiles;
D-048). Later match-3, word and trend-driven ones (Phase 8). Order and limits: D-016. `tools/test_templates.py` checks the
contract below for every built template (scenes present) and the rules part for templates
in progress.

## Template contract

A template is `templates/<name>/` with `template.json`, `project/` and `tests/`;
`tools/newgame.py` copies them over the scaffold base (tools/scaffold) and syncs the kit.

### Files

| Path | Role | Required |
| --- | --- | --- |
| `template.json` | `description`; optional `manifest` (merged into game.json, e.g. playtest defaults), `assets` (entries added to assets.json), `style` (colors and contrast pairs merged into design/style.json) | yes |
| `project/rules/rules.gd` | the rules (below); pure GDScript, no nodes | yes |
| `project/rules/solver.gd` | proves levels; used by `hint()` and the generator | games with levels |
| `project/rules/generator.gd` | `static generate(level)` → Dictionary with `steps`; optional `static params(level)`, `static summary(level, generated)` (row for tools/levels.py) | games with levels |
| `project/rules/levels.gd` | hand-made fixture levels for the rules tests | games with levels |
| `project/scenes/{menu,level,result}.{tscn,gd}` | screens for kit Flow; only display state and forward input (D-002) | yes |
| `project/i18n/{en,tr}.po` | every string the scenes use (`tr("KEY")`) | yes |
| `project/ui/palette.json`, `project/ui/items.json` | UI palette override; item colors/shapes | palette yes |
| `project/art/*.svg` | placeholder art from the style colors, listed in `template.json` assets | when used |
| `tests/test_rules.gd` | headless rules tests (rules gate) | yes |
| `tests/web_plan.gd` | prints `PLAN {...}` taps that win level 1 (tools/web_play.py, feel shots) | games with levels |

### Rules (`rules.gd`, called by kit/bridge runner, bots and the scenes)

- `new_game(seed, level) -> Dictionary` — deterministic for (seed, level).
- `legal_actions(state) -> Array`, `apply(state, action) -> Dictionary` (new state, the
  input unchanged), `is_done(state) -> bool`, `result(state) -> Dictionary` with at
  least `won` and `steps`.
- `hint(state) -> Variant` — a legal action toward a win (the greedy bot and the hint
  button use it), or null.
- Optional: `undo(state)` as a pure function of the history in the state.

### Level scene (`scenes/level.gd`, called by kit bridges and gates)

- Reads `Flow.params.level`; ends with `Flow.goto("result", {level, won, steps, stars})`
  and prints `TAPOWL won|lost level N`.
- `onboarding_target() -> Control` — the control the level-1 tutorial points at, or null
  (onboarding gate).
- Monetization only through kit `Ads`/`Iap`/`Analytics` (monetization gate); feel only
  through kit `Feel`, `Audio` and `UI.button` (feel review events).

### Gates a scaffolded template game must pass before a theme exists

launch, rules, solvable, difficulty, i18n, size, monetization, input, onboarding,
readability, assets (blank: those that do not need levels). brief, feel and store come
with a real game.
