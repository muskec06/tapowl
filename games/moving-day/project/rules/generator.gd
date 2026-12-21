# SPDX-License-Identifier: AGPL-3.0-or-later
# Block level generator. The layout depends on the level only (the seed only shuffles the
# tray, see rules.gd), so every player and bot sees the same puzzle for a level.
# A level is a board (rectangle with optional holes) cut into polyominoes grown at random
# from seed cells; the pieces are handed out turned at random when the level allows
# rotation. A cut is kept when the solver proves it within the budget and it is not
# trivial. Of the kept cuts the generator picks by solver effort (backtracks): early in a
# curve row the easier ones, late in the row the harder ones, so effort grows with level
# and the piece count (greedy steps) never drops.
extends RefCounted

const Shapes := preload("res://rules/shapes.gd")
const Solver := preload("res://rules/solver.gd")

## [first_level, width, height, pieces, min_size, max_size, rotate, holes]; last row repeats.
const CURVE := [
	[1, 3, 2, 2, 2, 4, false, 0],
	[3, 3, 3, 3, 2, 4, false, 0],
	[5, 4, 3, 3, 3, 5, false, 0],
	[8, 4, 4, 4, 3, 5, false, 0],
	[11, 4, 4, 4, 3, 5, true, 0],
	[14, 5, 4, 5, 3, 5, true, 1],
	[18, 5, 5, 6, 3, 5, true, 1],
	[23, 5, 5, 7, 3, 4, true, 1],
	[27, 6, 5, 8, 3, 5, true, 2],
]
const CANDIDATES := 8  # valid cuts compared per level
const MAX_ATTEMPTS := 400
const BUDGET := 20000

static var _cache := {}


static func params(level: int) -> Dictionary:
	var i := row_index(level)
	var r: Array = CURVE[i]
	var next_start: int = CURVE[i + 1][0] if i + 1 < CURVE.size() else r[0] + 4
	return {"width": r[1], "height": r[2], "pieces": r[3], "min_size": r[4],
			"max_size": r[5], "rotate": r[6], "holes": r[7],
			"row_start": r[0], "row_length": next_start - r[0]}


static func row_index(level: int) -> int:
	var index := 0
	for i in CURVE.size():
		if level >= CURVE[i][0]:
			index = i
	return index


## Row for tools/levels.py (kit bridge levels_dump.gd).
static func summary(level: int, gen: Dictionary) -> Dictionary:
	var p := params(level)
	return {"board": "%dx%d" % [p.width, p.height], "holes": p.holes, "pieces": gen.pieces.size(),
			"rotate": p.rotate, "steps": gen.steps, "nodes": gen.nodes,
			"backtracks": gen.backtracks, "attempts": gen.attempts}


## {board: [rows], pieces: [[rows]..], rotate, steps, nodes, backtracks, attempts}.
static func generate(level: int) -> Dictionary:
	if _cache.has(level):
		return _cache[level]
	var p := params(level)
	var rng := RandomNumberGenerator.new()
	var found := []
	var attempts := 0
	for attempt in MAX_ATTEMPTS:
		attempts = attempt + 1
		rng.seed = hash(["block-level", level, attempt])
		var cut := cut_board(p, rng)
		if cut.is_empty() or trivial(cut.pieces):
			continue
		var spec := {"board": cut.board, "pieces": cut.pieces, "rotate": p.rotate}
		var solution := Solver.solve(start_state(spec), BUDGET)
		if not solution.solved:
			continue
		spec.merge({"steps": solution.moves.size(), "nodes": solution.nodes,
				"backtracks": solution.backtracks})
		found.append(spec)
		if found.size() >= CANDIDATES:
			break
	if found.is_empty():
		push_error("block generator: no level %d" % level)
		return {}
	found.sort_custom(_easier)
	# Past the last curve row every level takes that row's hardest candidate.
	var t: float = clampf(float(level - p.row_start) / maxi(p.row_length - 1, 1), 0.0, 1.0)
	var best: Dictionary = found[roundi(t * (found.size() - 1))]
	best.attempts = attempts
	_cache[level] = best
	return best


static func _easier(a: Dictionary, b: Dictionary) -> bool:
	return a.backtracks < b.backtracks or (a.backtracks == b.backtracks and a.nodes < b.nodes)


## Board rows and piece rows, or {} when the growth gets stuck.
static func cut_board(p: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var w: int = p.width
	var h: int = p.height
	var owner := []
	owner.resize(w * h)
	owner.fill(-1)  # -1 free, -2 hole, >= 0 piece
	var cells := range(w * h)
	_shuffle(cells, rng)
	for i in p.holes:
		owner[cells[i]] = -2
	if not _connected(owner, w, h):
		return {}
	var free := cells.slice(p.holes)
	var sizes := []
	var frontier := []
	for k in p.pieces:
		owner[free[k]] = k
		sizes.append(1)
	var left: int = free.size() - p.pieces
	while left > 0:
		var order := range(p.pieces)
		_shuffle(order, rng)
		order.sort_custom(func(a, b): return sizes[a] < sizes[b])
		var grown := false
		for k in order:
			if sizes[k] >= p.max_size:
				continue
			frontier = _frontier(owner, w, h, k)
			if frontier.is_empty():
				continue
			owner[frontier[rng.randi_range(0, frontier.size() - 1)]] = k
			sizes[k] += 1
			left -= 1
			grown = true
			break
		if not grown:
			return {}
	if sizes.any(func(s): return s < p.min_size):
		return {}
	var board := []
	for y in h:
		var row := ""
		for x in w:
			row += "." if owner[y * w + x] == -2 else "#"
		board.append(row)
	var pieces := []
	for k in p.pieces:
		var shape := []
		for i in owner.size():
			if owner[i] == k:
				shape.append(Vector2i(i % w, i / w))
		shape = Shapes.normalize(shape)
		if p.rotate:
			shape = Shapes.rotated(shape, rng.randi_range(0, 3))
		pieces.append(rows_of(shape))
	return {"board": board, "pieces": pieces}


## A cut is trivial when every piece has the same shape (nothing to choose between).
static func trivial(pieces: Array) -> bool:
	var first: Array = Shapes.parse(pieces[0])
	return pieces.all(func(rows): return Shapes.parse(rows) == first)


## The start state the solver sees (same as rules.from_spec with the tray unshuffled).
static func start_state(spec: Dictionary) -> Dictionary:
	var w: int = spec.board[0].length()
	var cells := []
	for row in spec.board:
		for x in w:
			cells.append(-2 if row[x] == "." else -1)
	var placed := []
	placed.resize(spec.pieces.size())
	placed.fill(Vector3i(-1, -1, -1))
	return {"width": w, "height": spec.board.size(), "cells": cells,
			"pieces": spec.pieces.map(func(rows): return Shapes.parse(rows)),
			"rotate": spec.rotate, "placed": placed}


static func rows_of(shape: Array) -> Array:
	var size := Shapes.size_of(shape)
	var rows := []
	for y in size.y:
		var row := ""
		for x in size.x:
			row += "#" if shape.has(Vector2i(x, y)) else "."
		rows.append(row)
	return rows


static func _frontier(owner: Array, w: int, h: int, k: int) -> Array:
	var out := []
	for i in owner.size():
		if owner[i] != k:
			continue
		var x := i % w
		var y := i / w
		for n in [i - 1 if x > 0 else -1, i + 1 if x < w - 1 else -1,
				i - w if y > 0 else -1, i + w if y < h - 1 else -1]:
			if n >= 0 and owner[n] == -1 and not out.has(n):
				out.append(n)
	return out


static func _connected(owner: Array, w: int, h: int) -> bool:
	var start := owner.find(-1)
	var seen := {start: true}
	var stack := [start]
	while not stack.is_empty():
		var i: int = stack.pop_back()
		var x := i % w
		var y := i / w
		for n in [i - 1 if x > 0 else -1, i + 1 if x < w - 1 else -1,
				i - w if y > 0 else -1, i + w if y < h - 1 else -1]:
			if n >= 0 and owner[n] != -2 and not seen.has(n):
				seen[n] = true
				stack.append(n)
	return seen.size() == owner.count(-1)


static func _shuffle(a: Array, rng: RandomNumberGenerator) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t: Variant = a[i]
		a[i] = a[j]
		a[j] = t
