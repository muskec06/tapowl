# SPDX-License-Identifier: AGPL-3.0-or-later
# Polyomino helpers shared by the block rules, solver and generator. A shape is an Array
# of Vector2i cells normalized so the smallest x and y are 0, sorted row by row.
extends RefCounted


## Cells from rows of text: any char other than "." and " " is a cell.
static func parse(rows: Array) -> Array:
	var cells := []
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			if row[x] != "." and row[x] != " ":
				cells.append(Vector2i(x, y))
	return normalize(cells)


static func normalize(cells: Array) -> Array:
	if cells.is_empty():
		return []
	var low := Vector2i(cells[0])
	for c in cells:
		low = Vector2i(mini(low.x, c.x), mini(low.y, c.y))
	var out := cells.map(func(c): return Vector2i(c) - low)
	out.sort_custom(func(a, b): return a.y < b.y or (a.y == b.y and a.x < b.x))
	return out


## Turn a quarter turn clockwise `times` times.
static func rotated(cells: Array, times: int) -> Array:
	var out := cells.duplicate()
	for i in posmod(times, 4):
		out = out.map(func(c): return Vector2i(-c.y, c.x))
	return normalize(out)


## Rotations 0..3 that give distinct shapes (only 0 when rotation is off).
static func orientations(cells: Array, rotate: bool) -> Array:
	var seen := []
	var rots := []
	for r in (4 if rotate else 1):
		var s := rotated(cells, r)
		if not seen.has(s):
			seen.append(s)
			rots.append(r)
	return rots


static func size_of(cells: Array) -> Vector2i:
	var high := Vector2i.ZERO
	for c in cells:
		high = Vector2i(maxi(high.x, c.x), maxi(high.y, c.y))
	return high + Vector2i.ONE
