# Phase 0 / 05 — Gates v0

**Goal:** `tools/verify.py <id>` decides whether a game may move to the next stage.

**Tasks**
- `tools/verify.py <id> [--only a,b]`: runs gates and prints one line per gate
  (`PASS|FAIL <gate> <id> <reason>`), exit code 1 on any failure; details go to a log file.
- Gates in this step: launch, rules, solvable (uses greedy bot until a solver exists),
  difficulty (thresholds from game.json playtest block), i18n (missing keys), size
  (committed bytes per game against D-014).
- Stage map: which gates are required to leave each stage (PROJECT.md section 4);
  `verify.py <id> --stage` runs exactly those.
- CI: job "games" runs `verify.py --stage` only for ids from `registry.py changed`.
- Tests against a scaffolded `blank` game in a temp directory, including one failing case
  per gate.

**Done when:** tests green locally and in Actions; pushed.

**Out of scope:** input, onboarding, readability and monetization gates (they need the kit).
