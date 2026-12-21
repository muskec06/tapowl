# Moving Day (moving-day) — status

Template: block. Stage lives in game.json; this file keeps the step notes.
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

### brief — done
- Has: design/brief.md (30 levels from generator: 3x2..6x5, rotate from 11, holes from 14)
- Next step uses: rules/generator.gd CURVE, rules.gd hint()/undo()/stars_for()
- Run: `python3 tools/levels.py moving-day --dump 30`
- Review: 28/30 (note: rewarded undo mainly saves a star; scope rests on generator)
- Decision: undo pitched as "takes back a move without counting it" (keeps stars)

### scaffold — done
- Has: project/ from template block, kit 0.11.1 in project/addons/tapowl_kit/
- Next step: brief (design/brief.md)

## Tried and dropped
