# Patchwork — brief

Template: block. Replace each placeholder line; at most 60 lines. The reviewer sees only this
file and docs/rubric.md.

## Pitch
An empty quilt square lies on the sewing table: tap a fabric patch, then a spot on the
square, until every gap is stitched shut. Calm little puzzles that sew a whole quilt.

## Core loop
- Each level is a grid (the quilt square) and a tray of patches (polyominoes) whose
  cells add up exactly to the empty cells.
- Tap a patch in the tray, then a cell on the square: the patch is placed covering that
  cell if it fits. Tap a placed patch to take it back to the tray.
- Won when every cell is covered; there is no move limit and no loss, only fewer stars
  for more moves than the best solution (undo and restart always help).
- Undo (3 free per level), restart and hint are always on the bottom bar.

## Theme
- A warm sewing table seen from above: linen background, a wooden hoop frame around the
  square, chalk stitch lines between cells.
- Patches are fabric pieces, each with its own color and a simple print (dots, stripes,
  checks, stars, waves, leaves, hearts, diamonds), so color-blind players can tell them
  apart by pattern.
- No characters, brands or text on art; the title is plain type.

## Level plan
- 40 levels from the template generator: 2 patches on a 3x2 square at level 1, up to 8
  patches on a 6x5 square by level 27; effort rises inside each size step.
- Level 1 is guided: an arrow shows the patch to take and the cell to put it on.
- From level 11 patches can be turned (a Turn button appears under the tray).
- From level 14 some squares have sewn-on buttons: cells that stay uncovered.
- Meta reward: every 10 levels finish one quilt. The menu shows the current quilt,
  each won level adding its square in the patch colors with its stars, so progress is
  always visible; a finished quilt is folded onto a shelf of finished quilts.

## Feel
- Pick: the patch lifts and breathes softly; place: a soft pop with a stitch sound and
  the covered cells bounce once.
- A wrong cell: a small shake and a muted tap, never a loud buzzer.
- Win: confetti in fabric colors, a short "sewn" chime, stars popping in one by one.
- Idle life: the tutorial arrow drifts; the selected patch breathes.
- Reduce-motion setting removes shakes and bounces; haptics are light.

## Monetization
- Rewarded: hint (shows the next patch and where it goes) and extra undos after the free
  3; always offered by a popup the player can decline.
- Interstitial: never before level 5, then at most every 3 levels and only between
  levels, never inside one.
- Purchase: "remove ads" (one-time); fabric color packs later only if demo data asks.

## Risks
- Block-fill puzzles are common; the answer is the cozy sewing theme, pattern coding for
  accessibility and the growing quilt as a visible collection.
- Large late squares could feel like trial and error; the generator caps at 8 patches,
  every level is solver-checked and the hint always knows a full solution.
