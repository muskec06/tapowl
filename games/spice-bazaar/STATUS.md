# Spice Bazaar (spice-bazaar) — status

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

### verified — done (manual run)
- store/listing.json EN/TR: title (TR "Baharat Pazarı"), short (76/69 chars), full text from
  game.json/brief: 30 levels, 3 undos, rewarded hint/+3 undos, interstitials 5 then every 3, remove ads
- store/screenshots: 4 JPG (menu, level start, level mid, result) by `store.py shots`
- Gates: 14/14 pass (store added); game folder 1.2 MB
- Run: `python3 tools/store.py spice-bazaar check`
- Next step: demo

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

## Tried and dropped
(none)
