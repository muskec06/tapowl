# History

### scaffold — done
- Has: project/ from template block, kit 0.9.7 in project/addons/tapowl_kit/
- Next step: brief (design/brief.md)

### brief — phase-5/08a
- Theme chosen by the user: Patchwork Quilt (fabric patches sewn into a quilt square)
- design/brief.md: 40 levels, turn from 11, buttons (holes) from 14, quilt meta on menu
- Review 24/30 (all 4): define what counts as a move for stars (take-backs?); undo cap vs
  free take-back/restart is weak; no new rule after 14; quilt view is extra UI work
- Stage: greybox
- Next step: greybox (step 08b)

### greybox — phase-5/08b (cf89bd9)
- Has: playtest levels 40 (game.json); levels 28-40 use the last curve row (6x5, 8
  patches, 2 buttons), hardest candidate; steps 2..8, never drop
- Stars: every placement and take-back is a step; undo removes one; par = patch count
- Gates: launch, rules, solvable (400/400), size 0.20 MB; difficulty also passes; stage content
- Next step: content (08c): fabric art, hoop/linen, style.json, EN/TR, quilt view on menu
- Open/issue: no new rule after 14 (brief review); undo cap stays as briefed

### content — phase-5/08c (809980e)
- Text: EN/TR themed (squares, patches, sewing), TR title "Yamalı Yorgan"; intro lines
  TUTORIAL (1), TURN_INTRO (11), BUTTONS_INTRO (14) via level.gd intro_key()
- Menu: quilt of 10 squares (won levels sewn, block.svg + symbol in item colors),
  "Quilt n: k of 10", "Finished quilts: n" (menu.gd sewn_squares, finished_quilts)
- Gates: content set pass (difficulty 40 levels, i18n 52 texts fit, monetization, assets);
  input/readability/onboarding also pass; stage polish
- Next step: polish (08d): fabric prints, hoop/linen art, palette, style.json, OGG, feel

### polish — phase-5/08d (7fcd43c)
- Art (authored-svg): prints shape_0..7 (cream on fabric colors + stitch), block, cell,
  hoop (NinePatchRect, edge 22), button (hole cells), linen (tiled, level.gd add_linen)
- Palette: linen bg #efe6d8, terracotta buttons, 8 fabric colors; style.json 4 contrast pairs
- Sounds: tap/pop/success/fail OGG (synth), invalid taps play tap; result unearned stars muted
- Feel review 13/13 (design/feel.json); stage verified; size gate pass (1.2 MB folder)
- Next step: verified (08e): store listing EN/TR + 9:16 screenshots, 14/14 gates
