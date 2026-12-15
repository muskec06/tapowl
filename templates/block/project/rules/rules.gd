# SPDX-License-Identifier: AGPL-3.0-or-later
# Block puzzle rules (rules contract: templates/README.md). A board of cells must be
# covered exactly by a given set of polyomino pieces. An action is a Vector4i:
# (piece, x, y, rot) places an unplaced piece with its rotated shape's (0, 0) at board
# cell (x, y); (piece, -1, -1, -1) picks a placed piece back up. Won when every board
# cell is covered; never lost (a run ends by the step limit). Undo replays the move list
# without its last move. Pure functions over plain dictionaries; deterministic per seed.
extends RefCounted

const Shapes := preload("res://rules/shapes.gd")
const Solver := preload("res://rules/solver.gd")
const Levels := preload("res://rules/levels.gd")
const HOLE := -2  # not part of the board
const EMPTY := -1
const PICK := -1  # Vector4i(piece, PICK, PICK, PICK) picks a piece up
const UNPLACED := Vector3i(-1, -1, -1)

var solver_budget := 50000
var _plan := {}  # placement key -> next action, filled by hint()


## Level layout until the generator (phase-5/03) exists: hand-made levels in turn.
func new_game(seed_value: int, level: int) -> Dictionary:
	var spec: Dictionary = Levels.LEVELS[posmod(level - 1, Levels.LEVELS.size())]
	return from_spec(spec, seed_value, level)


## Build a start state from {board: [rows], pieces: [[rows], ..], rotate: bool}. Board
## rows use "." for a hole and any other char for a cell. The seed only shuffles the
## piece order in the tray, so the puzzle itself depends on the layout alone.
func from_spec(spec: Dictionary, seed_value: int, level := 0) -> Dictionary:
	var rows: Array = spec.board
	var w := 0
	for r in rows:
		w = maxi(w, r.length())
	var cells := []
	for y in rows.size():
		for x in w:
			var row: String = rows[y]
			cells.append(EMPTY if x < row.length() and row[x] != "." and row[x] != " " else HOLE)
	var pieces := []
	for p in spec.pieces:
		pieces.append(Shapes.parse(p))
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_value, level])
	for i in range(pieces.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t: Array = pieces[i]
		pieces[i] = pieces[j]
		pieces[j] = t
	var placed := []
	placed.resize(pieces.size())
	placed.fill(UNPLACED)
	return {"width": w, "height": rows.size(), "cells": cells, "pieces": pieces,
			"rotate": bool(spec.get("rotate", false)), "placed": placed, "level": level,
			"par": pieces.size(), "steps": 0, "moves": []}


func legal_actions(state: Dictionary) -> Array:
	if is_won(state):
		return []
	var actions := []
	for i in state.pieces.size():
		if state.placed[i] != UNPLACED:
			actions.append(Vector4i(i, PICK, PICK, PICK))
			continue
		for rot in Shapes.orientations(state.pieces[i], state.rotate):
			var shape := Shapes.rotated(state.pieces[i], rot)
			for y in state.height:
				for x in state.width:
					if fits(state, shape, Vector2i(x, y)):
						actions.append(Vector4i(i, x, y, rot))
	return actions


func apply(state: Dictionary, action: Variant) -> Dictionary:
	if not action is Vector4i or not is_legal(state, action):
		return state.duplicate(true)
	var next := state.duplicate(true)
	_act(next, action)
	next.steps += 1
	next.moves.append(action)
	return next


## Cheaper than legal_actions().has(action).
func is_legal(state: Dictionary, action: Vector4i) -> bool:
	if is_won(state) or action.x < 0 or action.x >= state.pieces.size():
		return false
	if action.y == PICK:
		return action.z == PICK and action.w == PICK and state.placed[action.x] != UNPLACED
	if state.placed[action.x] != UNPLACED:
		return false
	if not Shapes.orientations(state.pieces[action.x], state.rotate).has(action.w):
		return false
	return fits(state, Shapes.rotated(state.pieces[action.x], action.w), Vector2i(action.y, action.z))


func fits(state: Dictionary, shape: Array, at: Vector2i) -> bool:
	for c in shape:
		var p: Vector2i = at + c
		if p.x < 0 or p.y < 0 or p.x >= state.width or p.y >= state.height:
			return false
		if state.cells[p.y * state.width + p.x] != EMPTY:
			return false
	return true


func is_done(state: Dictionary) -> bool:
	return is_won(state)


func is_won(state: Dictionary) -> bool:
	return not state.cells.has(EMPTY)


func result(state: Dictionary) -> Dictionary:
	var won := is_won(state)
	var stars := stars_for(state) if won else 0
	return {"won": won, "steps": state.steps, "score": stars * 100, "stars": stars}


## 3 stars with no piece picked up again (steps = pieces), 2 up to 2 extra steps, else 1.
func stars_for(state: Dictionary) -> int:
	var par: int = state.get("par", 0)
	if par <= 0 or state.steps <= par:
		return 3
	return 2 if state.steps <= par + 2 else 1


## Board cells a placed piece covers (for the scenes).
func piece_cells(state: Dictionary, index: int) -> Array:
	var p: Vector3i = state.placed[index]
	if p == UNPLACED:
		return []
	var at := Vector2i(p.x, p.y)
	return Shapes.rotated(state.pieces[index], p.z).map(func(c): return at + c)


## Next action toward a solution: a placement that keeps the board solvable, or picking
## up the most recently placed piece that blocks every solution. Null when won or when the
## level cannot be solved within the budget.
func hint(state: Dictionary) -> Variant:
	if is_done(state):
		return null
	var key := placement_key(state)
	if _plan.has(key):
		return _plan[key]
	var solution := Solver.solve(state, solver_budget)
	if solution.solved:
		var walk := state
		for move in solution.moves:
			_plan[placement_key(walk)] = move
			walk = apply(walk, move)
		return _plan[key]
	for i in _placement_order(state):
		var lifted := apply(state, Vector4i(i, PICK, PICK, PICK))
		if Solver.solve(lifted, solver_budget).solved:
			_plan[key] = Vector4i(i, PICK, PICK, PICK)
			return _plan[key]
	return null


## Undo the last move: replay the other moves from an empty board.
func undo(state: Dictionary) -> Dictionary:
	if state.moves.is_empty():
		return state.duplicate(true)
	var replay := state.duplicate(true)
	for i in replay.cells.size():
		if replay.cells[i] >= 0:
			replay.cells[i] = EMPTY
	replay.placed.fill(UNPLACED)
	replay.moves = []
	replay.steps = 0
	for move in state.moves.slice(0, state.moves.size() - 1):
		_act(replay, move)
		replay.steps += 1
		replay.moves.append(move)
	return replay


## The board, pieces and where they sit; ignores the step count and history (hint cache key).
func placement_key(state: Dictionary) -> String:
	return var_to_str([state.width, state.cells, state.pieces, state.placed])


func _placement_order(state: Dictionary) -> Array:
	var order := []
	for i in range(state.moves.size() - 1, -1, -1):
		var piece: int = state.moves[i].x
		if state.placed[piece] != UNPLACED and not order.has(piece):
			order.append(piece)
	return order


func _act(state: Dictionary, action: Vector4i) -> void:
	if action.y == PICK:
		for i in state.cells.size():
			if state.cells[i] == action.x:
				state.cells[i] = EMPTY
		state.placed[action.x] = UNPLACED
		return
	var at := Vector2i(action.y, action.z)
	for c in Shapes.rotated(state.pieces[action.x], action.w):
		var p: Vector2i = at + c
		state.cells[p.y * state.width + p.x] = action.x
	state.placed[action.x] = Vector3i(action.y, action.z, action.w)
