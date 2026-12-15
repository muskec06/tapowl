# Phase 5 / 01 — Template contract and shared template tests

**Goal:** Adding a template is a checklist, not a rediscovery: the contract every template
meets is written down and tested for all built templates at once.

**Tasks**
- templates/README.md: the template contract — files a template owns (rules/rules.gd,
  generator, solver with `hint(state)`, levels.gd, scenes menu/level/result, i18n, ui
  palette and items, art), template.json keys (description, manifest playtest defaults,
  assets, style), what the bots and gates call.
- tools/test_templates.py: for every built template (has project/), scaffold a game and
  run rules determinism, solvable, difficulty, i18n, input, readability and assets gates;
  test_sort keeps only sort-specific cases.
- Any sort-only assumption found in tools/ (names, item kinds, container words) moves
  behind template.json or the rules contract.

**Done when:** test_templates passes for sort (and blank where it applies) in CI; pushed.

**Out of scope:** the block and merge templates themselves (02–07).
