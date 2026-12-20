# Spice Bazaar (spice-bazaar) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | done |
| verified | pending |
| demo | pending |

## Latest handoff notes

### polish — done (scheduled advance run)
- Art (authored SVG): clay pot item.svg, wooden stall shelf tube.svg (same nine-patch margins),
  spice symbols shape_0-7 (star anise, chili, bay leaf, saffron, cinnamon, pepper, clove, cardamom), bazaar icon.svg
- design/style.json: bazaar colors + notes; text contrast pairs (danger 4.48 → 3.0, particles only)
- Sounds: OGG set in project/audio (sounds.json), synth: entries dropped from assets.json
- Feel review 12/13 (design/feel.json); optional idle_life no; reviewer: shelves still read cool/navy
- Gates: all 14 polish gates pass; Run: `python3 tools/stage.py spice-bazaar todo`
- Next step: verified

### content — done (scheduled advance run)
- i18n/en.po, tr.po: bazaar text (stalls, shelves, spices); TR title "Baharat Pazarı"
- level.gd `intro_key(n)`: TUTORIAL at 1, INTRO_4 at 4, INTRO_16 at 16, else GOAL
- menu.gd: bazaar map, 3 streets x 10 lanterns from Save.level_stars (STREET_N), lit street in accent
- Gates: launch, rules, solvable, size, difficulty, i18n (53 keys, 60 texts fit), monetization, assets
- Run: `python3 tools/stage.py spice-bazaar todo`
- Next step: polish (bazaar SVG art for pots/shelves, sounds, feel shots)

### greybox — done (scheduled advance run)
- Generator matches the brief plan: `levels.py --dump 30` gives 30 levels, 3→7 spices,
  2 empty shelves, 4 per shelf, 7→25 moves, never drops; playtest.levels already 30
- No rules or generator change needed (template sort as scaffolded)
- Gates: launch, rules, solvable (greedy 300/300), size 0.20 MB; difficulty checked: pass
- Run: `python3 tools/stage.py spice-bazaar todo`
- Next step: content (EN/TR bazaar text, intro lines at levels 1/4/16, bazaar map meta)

## Tried and dropped
(none)
