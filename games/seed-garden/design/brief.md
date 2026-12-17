# Seed Garden — brief

Template: merge. Replace each placeholder line; at most 60 lines. The reviewer sees only this
file and docs/rubric.md.

## Pitch
A small garden bed full of seeds and sprouts: tap a plant, then the same plant next to it,
and they grow into the next stage. Grow the plants the gardener asks for before the
watering can runs dry.

## Core loop
- The bed is a grid of soil plots; each plot holds a plant of stage 1 to 9 (seed, sprout,
  seedling, bud, flower, bush, sapling, tree, great tree) or stays empty.
- Tap a plant, then an equal plant on a plot next to it (up, down, left, right): the second
  one grows one stage and the first plot is freed. The next seed from the seed bag (always
  visible, three ahead) drops into the freed plot.
- The goal row shows which plants to grow and how many (for example two flowers).
- Each merge costs one drop of water; the can shows the drops left.
- Won when every goal is grown; lost when the water runs out or no equal neighbors are left.
- Stars: 3 at or under the best solution's merges, 2 up to two more, else 1. A move is one
  merge; undo gives the drop back.
- Undo (3 free per level), restart and hint are always on the bottom bar.

## Theme
- A sunny garden bed seen from above: dark soil plots in a wooden frame, grass around it.
- Every stage has its own silhouette and a number badge (1-9), so stages read without
  color: round seed, two-leaf sprout, three-leaf seedling, closed bud, open flower, round
  bush, thin sapling, full tree, big tree with a wide crown.
- No characters, brands or text on art; the title is plain type.

## Level plan
- 30 levels from the template generator: a 2x2 bed with one merge at level 1, growing to a
  4x4 bed by level 21; the best solution rises from 1 to 7 merges and never drops.
- Level 1 is guided: an arrow shows the plant to take and the plant to grow.
- From level 3 the seed bag appears (new seeds drop into freed plots).
- From level 10 stones sit on some plots (blocked cells); two stones from level 21.
- From level 26 the watering can has no spare drops: the best solution is the only way.
- Meta reward: every won level plants its goal plant in the gardener's own garden shown on
  the menu; every 10 levels a garden row is complete and the menu shows it in bloom.

## Feel
- Pick: the plant lifts and sways softly; grow: a pop, leaves burst out, a soft rustle.
- Goal grown: its badge in the goal row pops with a sparkle and a chime.
- Wrong plot: a small shake and a muted tap, never a buzzer.
- Win: petals instead of confetti, stars popping in; fail: the can tips over gently.
- Idle life: the next seed in the bag breathes; the tutorial arrow drifts.
- Reduce-motion setting removes shakes and bounces; haptics are light.

## Monetization
- Rewarded: hint (shows the next merge) and extra undos after the free 3; always offered by
  a popup the player can decline.
- Interstitial: never before level 5, then at most every 3 levels and only between levels.
- Purchase: "remove ads" (one-time).

## Risks
- Merge games can feel random; here the seed bag is visible and every level is
  solver-checked with its move limit, so planning always wins.
- A tight move limit can frustrate; slack drops only from level 26 and undo, restart and
  hint are always there.
