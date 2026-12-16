# Patchwork (patchwork) — status

Template: block. Stage lives in game.json; this file keeps the step notes.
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

### content — phase-5/08c (809980e)
- Text: EN/TR themed (squares, patches, sewing), TR title "Yamalı Yorgan"; intro lines
  TUTORIAL (1), TURN_INTRO (11), BUTTONS_INTRO (14) via level.gd intro_key()
- Menu: quilt of 10 squares (won levels sewn, block.svg + symbol in item colors),
  "Quilt n: k of 10", "Finished quilts: n" (menu.gd sewn_squares, finished_quilts)
- Gates: content set pass (difficulty 40 levels, i18n 52 texts fit, monetization, assets);
  input/readability/onboarding also pass; stage polish
- Next step: polish (08d): fabric prints, hoop/linen art, palette, style.json, OGG, feel

### greybox — phase-5/08b (cf89bd9)
- Has: playtest levels 40 (game.json); levels 28-40 use the last curve row (6x5, 8
  patches, 2 buttons), hardest candidate; steps 2..8, never drop
- Stars: every placement and take-back is a step; undo removes one; par = patch count
- Gates: launch, rules, solvable (400/400), size 0.20 MB; difficulty also passes; stage content
- Next step: content (08c): fabric art, hoop/linen, style.json, EN/TR, quilt view on menu
- Open/issue: no new rule after 14 (brief review); undo cap stays as briefed

### brief — phase-5/08a
- Theme chosen by the user: Patchwork Quilt (fabric patches sewn into a quilt square)
- design/brief.md: 40 levels, turn from 11, buttons (holes) from 14, quilt meta on menu
- Review 24/30 (all 4): define what counts as a move for stars (take-backs?); undo cap vs
  free take-back/restart is weak; no new rule after 14; quilt view is extra UI work
- Stage: greybox
- Next step: greybox (step 08b)

## Tried and dropped
