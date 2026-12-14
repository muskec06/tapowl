# Tide Pools — older handoff notes

### polish — done (e2010e3)
- Has: beach palette (ui/palette.json, items.json), creature symbols shape_0..7, pool.svg,
  gate.svg (locked pool overlay), sand.svg (buried items), waves.svg backdrop tinted per
  10 levels with a slow sway; pointer fix from the template; kit 0.9.1; menu shot in web_plan
- Feel review 12/13 (design/feel.json); only idle_life no: events.md lists no tween loops,
  so the wave sway is invisible to the reviewer (feel.py could list set_loops lines)
- Next step uses: verified: store listing + screenshots (phase-2/07 store tool first)
- Open/issue: kit_sync deletes addons .uid files and import makes new ones (uid churn);
  hook/meta reward from the brief review still open

### content — done (1752187)
- Has: playtest levels 60 (curve 3→7 kinds, solver steps 7→25, flat 25 from level 30);
  themed EN/TR text (pools, creatures), intro lines at levels 1/21/36 (TUTORIAL, BURIED,
  GATE via level.gd _intro_key); monetization rewarded hint, undo, extra_container
- Next step uses: polish: palette/items.json, creature SVGs, gate and sand visuals, feel
- Run: python3 tools/levels.py tide-pools --dump 60; python3 tools/verify.py tide-pools --stage
- Open/issue: steps flat after 30 (7 kinds cap from brief); difficulty there comes from
  buried items and the gate only; meta reward for the hook still open (polish)

### greybox — done (262c0ec)
- Has: rules/generator.gd flags HIDDEN_FROM 21 (1 buried/pool), HIDDEN_DEEP_FROM 41 (2),
  GATE_FROM 36 (extra empty locked pool, solver proves levels with it closed);
  level.gd: tap a gate → rewarded "extra_container" → rules.unlock; game.json rewarded +extra_container
- Fix (also in templates/sort): undo keeps unlocks and undoes the last real move
- Next step uses: Generator.generate(level) → {containers, steps, locked, hidden}; tools/levels.py
- Run: python3 tools/verify.py tide-pools --stage
- Open/issue: gate and buried items are plain greybox (dimmed pool, grey ball) until polish

### brief — done (5ed3752)
- Has: design/brief.md (beach theme, 60 levels, hidden from 21, tide gate from 36),
  design/review.json 26/30 (hook 3); TR title "Gelgit Havuzları"; idea 0001 removed
- Next step uses: greybox: hidden items and locked tube via template flags
- Open/issue: reviewer: weak hook after level 24; add a visible meta reward
