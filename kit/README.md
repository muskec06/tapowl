# kit

Shared Godot addon used by every game: flow, save, ui, feel, audio, i18n, and the
ads / iap / analytics / consent interfaces. It is vendored into a game at scaffold time
(`project/addons/tapowl_kit/`) with a pinned version (D-004).

Empty until Phase 1. Module list: docs/PROJECT.md section 6.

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
  `PLAYTEST {"bot","episodes","wins","avg_steps","timeouts"}`. Episode i uses seed
  `seed + i`; an episode that hits max steps is a timeout and counts as no win.
- `bridge/bots.gd`: `random`, `idle` (never acts), `greedy` (uses `hint`, else the first action).
- Driven by `python3 tools/playtest.py <id> --bot <name> [--episodes N]`.
