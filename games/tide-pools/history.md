# Tide Pools — older handoff notes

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

### demo — done (0697917)
- Link: https://muskec06.github.io/tapowl/tide-pools/ (site index lists it as sort · demo)
- Pages run at 390x844 (web_play --url): level 1 solved in 7 moves, 3 stars, no console errors
- Export: web 32.5 MB (wasm 32.0 MB, pck 0.15 MB); store screenshots 0.3 MB
- Next: release only on the user's decision (stage.py never advances demo → release)
- Open/issue: hook/meta reward (beach collection) from the brief review; idle life not seen
  by the feel reviewer; kit_sync uid churn; wasm size is the engine (Phase 3 size work)

### fix-touch-tap — done (a965378)
- Phone taps on pools counted twice (touch + emulated click), so a selected pool was
  deselected at once and no move happened; level.gd is_tap() fixes it (same in the template)
- level.gd prints "TAPOWL won level N" for web_play; feel re-reviewed 12/13 (design/feel.json)
- Run: python3 tools/web_play.py tide-pools --url https://muskec06.github.io/tapowl/tide-pools/

### size — measured (eddcddc)
- game.json size (2026-12-15, stock templates): web 31.0 MB, download 9.3 MB gzip; APK 53.2 MB;
  AAB 53.1 MB; Play download arm64-v8a 26.3 MB, armeabi-v7a 29.1 MB
- Budgets (warnings until phase-3/06): web 8 MB, Android 20 MB, both over now
- Pack: 160 KB; test bridges (addons/tapowl_kit/bridge/*) ship in exports (exclude in 05/06)
- Run: python3 tools/size.py tide-pools [--android apk/sizes.json aab/sizes.json] --record
