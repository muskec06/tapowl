# SPDX-License-Identifier: AGPL-3.0-or-later
# Merge puzzle rules (rules contract: templates/README.md). A grid holds tiles with levels
# 1..9 (0 empty, -1 blocked). A move Vector2i(from, to) merges two equal tiles on
# orthogonally adjacent cells: `to` goes up one level, `from` is emptied and the next tile
# of the visible queue (if any is left) drops into it. Every merge counts toward the goal
# ([[level, count], ..]: make that many tiles of that level). Won when the goal is met
# within the move limit; lost when moves run out or no merge is left. Undo replays the
# move list without its last move. Pure functions over plain dictionaries (D-002).
extends RefCounted

const Solver := preload("res://rules/solver.gd")
const Levels := preload("res://rules/levels.gd")
const BLOCKED := -1
const EMPTY := 0
const MAX_LEVEL := 9

var solver_budget := 40000
var _plan := {}  # state key -> next move, filled by hint()


## Level layout until the generator (phase-5/06) exists: hand-made levels in turn.
func new_game(seed_value: int, level: int) -> Dictionary:
	var spec: Dictionary = Levels.LEVELS[posmod(level - 1, Levels.LEVELS.size())]
	return from_spec(spec, seed_value, level)


## Build a start state from {board: [rows], queue: [levels], goal: [[level, count]..],
## moves: limit}. Board rows: "1".."9" a tile, "." empty, "#" blocked. The puzzle does not
## depend on the seed (nothing random is left once the queue is shown).
func from_spec(spec: Dictionary, _seed_value: int, level := 0) -> Dictionary:
	var rows: Array = spec.board
	var w := 0
	for r in rows:
		w = maxi(w, r.length())
	var cells := []
	for y in rows.size():
		var row: String = rows[y]
		for x in w:
			var ch := row[x] if x < row.length() else "."
			cells.append(BLOCKED if ch == "#" else (int(ch) if ch.is_valid_int() else EMPTY))
	var goal := []
	for g in spec.goal:
		goal.append([int(g[0]), int(g[1])])
	var start := {"cells": cells, "next": 0, "made": {}}
	var state := start.duplicate(true)
	state.merge({"width": w, "height": rows.size(), "queue": spec.get("queue", []).duplicate(),
			"goal": goal, "limit": int(spec.moves), "level": level,
			"par": int(spec.get("steps", 0)), "steps": 0, "moves": [], "start": start})
	return state


func legal_actions(state: Dictionary) -> Array:
	if is_won(state) or state.steps >= state.limit:
		return []
	var actions := []
	var w: int = state.width
	for i in state.cells.size():
		var v: int = state.cells[i]
		if v < 1 or v >= MAX_LEVEL:
			continue
		for n in neighbors(state, i):
			if state.cells[n] == v:
				actions.append(Vector2i(i, n))
	return actions


func neighbors(state: Dictionary, i: int) -> Array:
	var w: int = state.width
	var x := i % w
	var y := i / w
	var out := []
	if x > 0:
		out.append(i - 1)
	if x < w - 1:
		out.append(i + 1)
	if y > 0:
		out.append(i - w)
	if y < state.height - 1:
		out.append(i + w)
	return out


func is_legal(state: Dictionary, action: Variant) -> bool:
	if not action is Vector2i or is_won(state) or state.steps >= state.limit:
		return false
	var n: int = state.cells.size()
	if action.x < 0 or action.y < 0 or action.x >= n or action.y >= n:
		return false
	var v: int = state.cells[action.x]
	return v >= 1 and v < MAX_LEVEL and state.cells[action.y] == v \
			and neighbors(state, action.x).has(action.y)


func apply(state: Dictionary, action: Variant) -> Dictionary:
	if not is_legal(state, action):
		return state.duplicate(true)
	var next := state.duplicate(true)
	_merge(next, action)
	next.steps += 1
	next.moves.append(action)
	return next


func is_done(state: Dictionary) -> bool:
	return is_won(state) or legal_actions(state).is_empty()


func is_won(state: Dictionary) -> bool:
	for g in state.goal:
		if int(state.made.get(g[0], 0)) < g[1]:
			return false
	return true


func moves_left(state: Dictionary) -> int:
	return state.limit - state.steps


## The tile that drops next, or 0 when the queue is used up.
func next_tile(state: Dictionary) -> int:
	return state.queue[state.next] if state.next < state.queue.size() else EMPTY


func result(state: Dictionary) -> Dictionary:
	var won := is_won(state)
	var stars := stars_for(state) if won else 0
	return {"won": won, "steps": state.steps, "score": stars * 100, "stars": stars}


## 3 stars at or under par (the solver's move count), 2 up to par + 2, else 1.
func stars_for(state: Dictionary) -> int:
	var par: int = state.get("par", 0)
	if par <= 0 or state.steps <= par:
		return 3
	return 2 if state.steps <= par + 2 else 1


## Best next merge from the solver (cached along the solved path), or null.
func hint(state: Dictionary) -> Variant:
	if is_done(state):
		return null
	var key := Solver.key(state)
	if not _plan.has(key):
		var solution := Solver.solve(state, solver_budget)
		if not solution.solved:
			return null
		var walk := state
		for move in solution.moves:
			_plan[Solver.key(walk)] = move
			walk = apply(walk, move)
	return _plan.get(key)


## Undo the last move: replay the other moves from the start state.
func undo(state: Dictionary) -> Dictionary:
	if state.moves.is_empty():
		return state.duplicate(true)
	var replay := state.duplicate(true)
	replay.merge(state.start.duplicate(true), true)
	replay.moves = []
	replay.steps = 0
	for move in state.moves.slice(0, state.moves.size() - 1):
		_merge(replay, move)
		replay.steps += 1
		replay.moves.append(move)
	return replay


func _merge(state: Dictionary, action: Vector2i) -> void:
	var v: int = state.cells[action.y] + 1
	state.cells[action.y] = v
	state.made[v] = int(state.made.get(v, 0)) + 1
	state.cells[action.x] = next_tile(state)
	if state.next < state.queue.size():
		state.next += 1
