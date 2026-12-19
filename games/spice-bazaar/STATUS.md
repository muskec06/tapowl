# Spice Bazaar (spice-bazaar) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | done |
| polish | pending |
| verified | pending |
| demo | pending |

## Latest handoff notes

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

### brief — phase-6/06 advance dry run (59d8060)
- Started from ideas/0001-spice-bazaar.md by `ideas.py start` (idea kept in design/idea.md);
  theme from the idea, no user question
- design/brief.md: 30 levels as the sort generator makes them (3→7 spices, 2 empty shelves,
  4 per shelf, 7→25 moves); pot symbols per spice; bazaar map meta (3 streets of 10)
- Review 28/30 (first review 28 flagged a wrong level-16 line; fixed, reviewed again)
- Next step: greybox: levels.py --dump 30 matches the plan; launch/rules/solvable gates

## Tried and dropped
