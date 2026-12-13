# Phase 0 / 04 — Rules and bot harness

**Goal:** Bots can play any game's rules headless and report results as one JSON line.

**Tasks**
- Rules contract (documented in kit/README.md): `new_game(seed, level) -> state`,
  `legal_actions(state)`, `apply(state, action) -> state`, `is_done(state)`,
  `result(state)` (win/loss, steps, score); states are plain dictionaries.
- Headless runner script in the kit bridge: loads a game's rules, plays N episodes with
  a named bot, prints `{"bot":..,"episodes":..,"wins":..,"avg_steps":..}`.
- Bots: random, idle (never acts), greedy (uses an optional `hint(state)` from the rules).
- `tools/playtest.py <id> --bot <name> --episodes N`: runs the runner through
  tools/godot.py and returns the parsed line; quiet by default.
- Implement the contract in the `blank` template with a trivial rule set and test
  determinism (same seed, same result).

**Done when:** tests green locally and in Actions; pushed.

**Out of scope:** solver, difficulty thresholds, rendering.
