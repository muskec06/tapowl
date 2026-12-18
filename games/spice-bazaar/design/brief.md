# Spice Bazaar — brief

Template: sort. The reviewer sees only this file and docs/rubric.md.

## Pitch
Sort spice jars onto the shelves of a lantern-lit caravan bazaar until every shelf holds
one spice; each tidy stall lights up on the bazaar map.

## Core loop
- Tap a shelf, then another: the top run of equal jars moves onto an empty shelf or onto
  the same spice, as far as there is room (4 jars per shelf).
- A level is won when every shelf is empty or full of one spice. It is lost only when no
  move is left; undo (3 free per level) and restart are always there.
- Stars: 3 at or under the solver's move count, 2 up to one and a half times it, else 1.

## Theme
- A desert caravan bazaar at dusk: warm sand and terracotta, deep indigo sky, brass
  lanterns. Shelves are carved wooden stall shelves; jars are clay pots.
- Every spice has its own color and its own symbol on the pot (star anise, chili, leaf,
  saffron flower, cinnamon stick, pepper grain, clove), so play never depends on color.
- Menu: a bazaar map; each won level lights one stall lantern, ten stalls light a street.

## Level plan
- 30 levels, all generated and proved by the solver; solution length grows 7 → 25 moves
  and never drops.
- Spice kinds grow with the level: 3 kinds (1-3), 4 (4-8), 5 (9-15), 6 (16-23), 7 (24-30);
  always 2 empty shelves, 4 jars per shelf.
- Intro lines when something new appears: first level (how to move), level 4 (a new
  spice joins the stall), level 16 (six spices, so plan two moves ahead).
- Three streets of ten stalls on the map; a street lit is the chapter reward.

## Feel
- Move: the jar run lifts, arcs to the new shelf and settles with a soft clay tap.
- Shelf complete: the shelf glows, a short chime, a few spice-dust particles.
- Win: the stall lantern lights on the result screen, stars pop in one by one.
- Invalid tap: a small shake and a muted tap; no penalty.
- Light haptics on move and win; reduce-motion setting turns arcs into fades.

## Monetization
- Rewarded video: a hint (the next move of a solution) or three more undos; optional,
  every level is solvable without them.
- Interstitials only between levels, from level 5, every 3 levels; never inside a level.
- One purchase: remove ads (non-consumable).

## Risks
- Sort is a crowded mechanic: the pot symbols, the warm dusk palette and the bazaar map
  carry the identity; the game reads as "tidy a market" not "pour liquids".
- Seven spices on a phone screen can get small: pots stay at least 48 px, symbols bold.
