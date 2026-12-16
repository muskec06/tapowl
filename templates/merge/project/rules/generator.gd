# SPDX-License-Identifier: AGPL-3.0-or-later
# Merge level generator. The layout depends on the level only, so every player and bot
# sees the same puzzle for a level. A level is a filled grid of random low tiles (with
# blocked cells from a curve row), a random queue, and a goal taken from a random playout
# (the highest tile it made, as many as it made). The solver then finds the shortest
# solution; the move limit is that length plus the row's slack. A level is kept when its
# shortest solution lies in the level's band; bands rise with level, so greedy steps never
# drop, and the slack shrinks, so the margin for wasted moves does too.
extends RefCounted

const Rules := preload("res://rules/rules.gd")
const Solver := preload("res://rules/solver.gd")

## [first_level, width, height, start_max, queue, slack, blocked]; the last row repeats.
const CURVE := [
	[1, 2, 2, 1, 0, 1, 0],
	[3, 3, 2, 2, 2, 2, 0],
	[6, 3, 3, 2, 3, 2, 0],
	[10, 3, 3, 3, 4, 1, 1],
	[15, 4, 3, 3, 5, 1, 1],
	[21, 4, 4, 3, 6, 1, 2],
	[26, 4, 4, 3, 8, 0, 2],
]
const BAND_SLOPE := 0.22
const BAND_CAP := 7
const MAX_ATTEMPTS := 60
const PLAYOUT := 16  # longest random playout that sets the goal
const BUDGET := 30000

static var _cache := {}


static func params(level: int) -> Dictionary:
	var r: Array = CURVE[0]
	for row in CURVE:
		if level >= row[0]:
			r = row
	return {"width": r[1], "height": r[2], "start_max": r[3], "queue": r[4], "slack": r[5],
			"blocked": r[6]}


## Shortest-solution band of a level: [band_start(level), band_start(level + 1)].
static func band_start(level: int) -> int:
	return mini(1 + floori((level - 1) * BAND_SLOPE), BAND_CAP)


## Row for tools/levels.py (kit bridge levels_dump.gd).
static func summary(level: int, gen: Dictionary) -> Dictionary:
	var p := params(level)
	var goal := ", ".join(gen.goal.map(func(g): return "%dx%d" % [g[1], g[0]]))
	return {"board": "%dx%d" % [p.width, p.height], "queue": gen.queue.size(), "goal": goal,
			"steps": gen.steps, "moves": gen.moves, "nodes": gen.nodes,
			"attempts": gen.attempts}


## {board, queue, goal, moves, steps, nodes, attempts}.
static func generate(level: int) -> Dictionary:
	if _cache.has(level):
		return _cache[level]
	var p := params(level)
	var low := band_start(level)
	var high := band_start(level + 1)
	var rules := Rules.new()
	var rng := RandomNumberGenerator.new()
	var best := {}
	var attempts := 0
	for attempt in MAX_ATTEMPTS:
		attempts = attempt + 1
		rng.seed = hash(["merge-level", level, attempt])
		var spec := deal(p, rng)
		var goal := playout_goal(rules, spec, high + (2 if low > 1 else 0), rng)
		if goal.is_empty():
			continue
		spec.goal = goal
		spec.moves = PLAYOUT
		var solution := Solver.solve(rules.from_spec(spec, 0, level), BUDGET)
		if not solution.solved:
			continue
		var steps: int = solution.moves.size()
		spec.moves = steps + p.slack
		spec.merge({"steps": steps, "nodes": solution.nodes})
		if steps >= low and steps <= high:
			best = spec
			break
		if best.is_empty() or _distance(steps, low, high) < _distance(best.steps, low, high):
			best = spec
	if best.is_empty():
		push_error("merge generator: no level %d" % level)
		return {}
	best.attempts = attempts
	_cache[level] = best
	return best


## A filled board of tiles 1..start_max with blocked cells, and a queue.
static func deal(p: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var cells := []
	for i in p.width * p.height:
		cells.append(str(_tile(p.start_max, rng)))
	var order := range(cells.size())
	for i in range(order.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t: int = order[i]
		order[i] = order[j]
		order[j] = t
	for i in p.blocked:
		cells[order[i]] = "#"
	var board := []
	for y in p.height:
		board.append("".join(cells.slice(y * p.width, (y + 1) * p.width)))
	var queue := []
	for i in p.queue:
		queue.append(_tile(p.start_max, rng))
	return {"board": board, "queue": queue}


## Low tiles are more common: level k has weight 2^(start_max - k).
static func _tile(start_max: int, rng: RandomNumberGenerator) -> int:
	var total := (1 << start_max) - 1
	var r := rng.randi_range(1, total)
	var level := 1
	var weight := 1 << (start_max - 1)
	while r > weight and level < start_max:
		r -= weight
		weight >>= 1
		level += 1
	return level


## Play random merges (preferring higher tiles half the time) for up to `length` moves;
## the goal is the highest tile made and how many of it were made. {} when no merge.
static func playout_goal(rules: RefCounted, spec: Dictionary, length: int,
		rng: RandomNumberGenerator) -> Array:
	var probe := spec.duplicate(true)
	probe.goal = [[Rules.MAX_LEVEL, 99]]
	probe.moves = PLAYOUT
	var state: Dictionary = rules.from_spec(probe, 0, 0)
	for i in mini(length, PLAYOUT):
		var actions: Array = rules.legal_actions(state)
		if actions.is_empty():
			break
		var move: Vector2i = actions[rng.randi_range(0, actions.size() - 1)]
		if rng.randf() < 0.5:
			for a in actions:
				if state.cells[a.y] > state.cells[move.y]:
					move = a
		state = rules.apply(state, move)
	if state.made.is_empty():
		return []
	var top: int = state.made.keys().max()
	return [[top, int(state.made[top])]]


static func _distance(steps: int, low: int, high: int) -> int:
	return maxi(low - steps, steps - high) if steps < low or steps > high else 0
