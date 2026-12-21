# Moving Day — brief

Template: block (polyomino board fill; variations are the rotate flag and blocked cells).

## Pitch
Pack the moving van: drag every box onto the van floor until no gap is left. Each packed
van unpacks into a room of a seaside cottage that slowly fills with furniture.

## Core loop
- The van floor is a grid; the tray below holds the level's boxes (polyomino shapes).
- Drag a box onto the floor; it snaps if it fits on free floor cells. Tap a placed box to
  lift it back to the tray. From level 11, tap a box in the tray to turn it 90 degrees.
- Won when every floor cell is covered (the boxes always fill the floor exactly). There is
  no loss: the player can lift boxes and retry freely.
- Stars: 3 when every box is placed once with no lift (moves = boxes), 2 with up to 2
  extra moves, else 1.

## Theme
A family moves from the city to a small seaside cottage. Boxes are flat-colored crates
labeled with simple icons (sofa, lamp, books, plates, plants), drawn as rounded squares
with a tape stripe. Warm sand, sea blue and soft coral; morning light, calm and cozy.
Each finished van adds one item to the cottage room shown on the menu.

## Level plan
30 levels from the generator; each row of the difficulty curve repeats with growing search:
- 1-7: van floors 3x2 to 4x3, 2-3 boxes, no turning — learn drag and snap.
- 8-10: 4x4 floor, 4 boxes; first levels where a wrong first box forces a lift.
- 11-13: turning starts (the new rule, introduced with one hint card).
- 14-17: 5x4 floor with 1 blocked cell (a wheel well), 5 boxes.
- 18-26: 5x5 floor, 1 blocked cell, 6 then 7 boxes.
- 27-30: 6x5 floor, 2 blocked cells, 8 boxes — the final full van.
Every level is checked solvable by the solver; levels within a row get harder by the
number of dead ends the solver meets.

## Feel
- Pick up: the box lifts with a small scale-up and shadow; soft cardboard tap.
- Snap: the box drops with a squash and a thud; a short haptic tick.
- Does not fit: the box slides back to the tray with a gentle wobble, no harsh sound.
- Win: the van doors close, confetti of packing peanuts, a 3-step chime, stars count up,
  then the new furniture item drops into the cottage room.

## Monetization
- Rewarded "hint": shows where one box goes (lifts a wrong box first if needed).
- Rewarded "undo": takes back the last move without counting it, so a wrong box does not
  cost a star (lifting a box by hand counts as a move; undo does not).
- Interstitial only between levels, from level 5, every 3 levels; never inside a van.
- One purchase: "Remove ads" (2.99 USD), non-consumable.

## Risks
- Box shapes must stay readable on small phones: each box has one solid color, a thick
  outline and a gap between cells of different boxes; the floor scales to fit the width.
- Later levels may feel like trial and error: the hint always gives a step that keeps the
  van solvable, and stars reward planning rather than speed.
