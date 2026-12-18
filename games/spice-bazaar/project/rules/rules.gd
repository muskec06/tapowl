# SPDX-License-Identifier: AGPL-3.0-or-later
# Sort puzzle rules (rules contract: kit/README.md). Containers hold colored items
# (ints, bottom to top). A move takes the top run of one color onto an empty container
# or a matching top, as many items as fit. Won when every container is empty or full of
# one color; lost when no move is left. Undo replays the move list without its last move.
# Pure functions over plain dictionaries; deterministic per seed (D-002).
extends RefCounted

const Generator := preload("res://rules/generator.gd")
const Solver := preload("res://rules/solver.gd")
const UNLOCK := -1  # Vector2i(container, UNLOCK) in the move list unlocks a container

var solver_budget := 20000
var _plan := {}  # real state key -> next move, filled by hint()


func new_game(seed_value: int, level: int) -> Dictionary:
	return from_spec(Generator.generate(level), seed_value, level)


## Build a start state from a layout {capacity, containers, optional locked/hidden}.
## The seed only relabels colors, so solver steps (difficulty) depend on the layout alone.
func from_spec(spec: Dictionary, seed_value: int, level := 0) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_value, level])
	var colors := _color_count(spec.containers)
	var perm := range(colors)
	_shuffle(perm, rng)
	var containers := []
	for c in spec.containers:
		containers.append(c.map(func(x): return perm[x]))
	var n := containers.size()
	var locked: Array = spec.locked.duplicate() if spec.has("locked") else _filled(n, false)
	var hidden: Array = spec.hidden.duplicate() if spec.has("hidden") else _filled(n, 0)
	var start := {"containers": containers, "locked": locked, "hidden": hidden}
	var state := start.duplicate(true)
	state.merge({"capacity": spec.capacity, "colors": colors, "level": level,
			"par": int(spec.get("steps", 0)), "steps": 0, "moves": [], "start": start})
	return state


func legal_actions(state: Dictionary) -> Array:
	if is_won(state):
		return []
	var actions := []
	var n: int = state.containers.size()
	for from in n:
		for to in n:
			if from != to and move_amount(state, from, to) > 0:
				actions.append(Vector2i(from, to))
	return actions


func apply(state: Dictionary, action: Variant) -> Dictionary:
	if not action is Vector2i or not legal_actions(state).has(action):
		return state.duplicate(true)
	var next := state.duplicate(true)
	_move(next, action.x, action.y)
	next.steps += 1
	next.moves.append(action)
	return next


func is_done(state: Dictionary) -> bool:
	return is_won(state) or legal_actions(state).is_empty()


func is_won(state: Dictionary) -> bool:
	for c in state.containers:
		if c.is_empty():
			continue
		if c.size() != state.capacity or c.any(func(x): return x != c[0]):
			return false
	return true


func result(state: Dictionary) -> Dictionary:
	var won := is_won(state)
	var stars := stars_for(state) if won else 0
	return {"won": won, "steps": state.steps, "score": stars * 100, "stars": stars}


## 3 stars at or under par (the generator's solution length), 2 up to 1.5x par, else 1.
func stars_for(state: Dictionary) -> int:
	var par: int = state.get("par", 0)
	if par <= 0 or state.steps <= par:
		return 3
	return 2 if state.steps * 2 <= par * 3 else 1


## Tubes that are full of one color (finished).
func complete_tubes(state: Dictionary) -> Array:
	var done := []
	for i in state.containers.size():
		var c: Array = state.containers[i]
		if c.size() == state.capacity and c.all(func(x): return x == c[0]):
			done.append(i)
	return done


## Best next move from the solver (cached along the solved path), or null.
func hint(state: Dictionary) -> Variant:
	if is_done(state):
		return null
	var key := real_key(state)
	if not _plan.has(key):
		var solution := Solver.solve(state, solver_budget)
		if not solution.solved:
			return null
		var walk := state
		for move in solution.moves:
			_plan[real_key(walk)] = move
			walk = apply(walk, move)
	return _plan.get(key)


## Undo the last move: replay the other moves from the start state. Unlocks are kept
## (a paid-for unlock is never taken back).
func undo(state: Dictionary) -> Dictionary:
	var last := -1
	for i in range(state.moves.size() - 1, -1, -1):
		if state.moves[i].y != UNLOCK:
			last = i
			break
	if last < 0:
		return state.duplicate(true)
	var replay := state.duplicate(true)
	replay.merge(state.start.duplicate(true), true)
	replay.moves = []
	replay.steps = 0
	var kept: Array = state.moves.slice(0, last) + state.moves.slice(last + 1)
	for move in kept:
		if move.y == UNLOCK:
			replay = unlock(replay, move.x)
		else:
			_move(replay, move.x, move.y)
			replay.steps += 1
			replay.moves.append(move)
	return replay


## Unlock a locked container (e.g. after a rewarded video); recorded for undo.
func unlock(state: Dictionary, index: int) -> Dictionary:
	var next := state.duplicate(true)
	if index >= 0 and index < next.locked.size() and next.locked[index]:
		next.locked[index] = false
		next.moves.append(Vector2i(index, UNLOCK))
	return next


## Items a move from -> to would carry (0 when illegal).
func move_amount(state: Dictionary, from: int, to: int) -> int:
	return Solver.amount(state.containers, state.capacity, state.locked, from, to)


func visible_items(state: Dictionary, index: int) -> Array:
	var c: Array = state.containers[index]
	var shown := c.duplicate()
	for i in mini(state.hidden[index], c.size()):
		shown[i] = -1  # hidden item
	return shown


func real_key(state: Dictionary) -> String:
	return Solver.key(state.containers, state.locked, false)


func _move(state: Dictionary, from: int, to: int) -> void:
	var amount := move_amount(state, from, to)
	for i in amount:
		state.containers[to].append(state.containers[from].pop_back())
	var left: int = state.containers[from].size()
	state.hidden[from] = mini(state.hidden[from], maxi(left - 1, 0))


static func _color_count(containers: Array) -> int:
	var top := -1
	for c in containers:
		for x in c:
			top = maxi(top, x)
	return top + 1


static func _filled(n: int, value: Variant) -> Array:
	var a := []
	a.resize(n)
	a.fill(value)
	return a


static func _shuffle(items: Array, rng: RandomNumberGenerator) -> void:
	for i in range(items.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = items[i]
		items[i] = items[j]
		items[j] = tmp
