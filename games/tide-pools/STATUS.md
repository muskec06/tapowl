# Tide Pools (tide-pools) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | done |
| verified | done |
| demo | pending |

## Latest handoff notes

### verified — done (864f9b7)
- Has: store/listing.json EN/TR (from the brief; free-to-play terms match level.gd: 3 undos,
  rewarded hint/undo/gate, interstitial from level 5), store/screenshots 4x1080x1920 (0.3 MB)
- tests/web_plan.gd synced with the template (--phone WxH for store shots)
- Export: web 32.5 MB total (wasm 32.0 MB, pck 0.15 MB); committed game files 0.45 MB
- Next step uses: demo: tools/publish web demo of games at stage demo
- Run: python3 tools/store.py tide-pools check; python3 tools/stage.py tide-pools advance
- Open/issue: hook/meta reward from the brief review still open; uid churn after kit_sync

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

## Tried and dropped
