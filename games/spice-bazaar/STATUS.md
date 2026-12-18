# Spice Bazaar (spice-bazaar) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | pending |
| content | pending |
| polish | pending |
| verified | pending |
| demo | pending |

## Latest handoff notes

### brief — phase-6/06 advance dry run (59d8060)
- Started from ideas/0001-spice-bazaar.md by `ideas.py start` (idea kept in design/idea.md);
  theme from the idea, no user question
- design/brief.md: 30 levels as the sort generator makes them (3→7 spices, 2 empty shelves,
  4 per shelf, 7→25 moves); pot symbols per spice; bazaar map meta (3 streets of 10)
- Review 28/30 (first review 28 flagged a wrong level-16 line; fixed, reviewed again)
- Next step: greybox: levels.py --dump 30 matches the plan; launch/rules/solvable gates

### scaffold — done
- Has: project/ from template sort, kit 0.9.7 in project/addons/tapowl_kit/
- Next step: brief (design/brief.md)

## Tried and dropped
