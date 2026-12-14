# Tide Pools (tide-pools) — status

Template: sort. Stage lives in game.json; this file keeps the step notes.
Rules: CLAUDE.md → "Session order" (same limits as docs/STATUS.md).

| Stage | Status |
| --- | --- |
| brief | done |
| greybox | done |
| content | pending |
| polish | pending |
| verified | pending |
| demo | pending |

## Latest handoff notes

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
- Next step uses: greybox: hidden items and locked tube via template flags in the game's
  rules/generator copy; tide-gate levels must stay solvable with the gate closed (test it)
- Run: python3 tools/verify.py tide-pools --stage
- Open/issue: reviewer: weak hook after level 24 (only flags + backdrop); add a visible
  meta reward (e.g. beach collection) at content or polish

### scaffold — done
- Has: project/ from template sort, kit 0.9.0 in project/addons/tapowl_kit/
- Next step: brief (design/brief.md)

## Tried and dropped
