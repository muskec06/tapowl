# SPDX-License-Identifier: AGPL-3.0-or-later
# Sort level generator. The layout depends on the level only (seed only relabels colors,
# see rules.gd), so every player and bot sees the same difficulty for a level.
# A level is built by dealing a shuffled solved set into full tubes plus empty tubes, then
# kept only if the solver proves it within the budget and its solution length lies in the
# level's band. Bands never overlap downward, so solver steps never drop with level.
extends RefCounted

const Solver := preload("res://rules/solver.gd")

## [first_level, colors, empty tubes, capacity]; the last row repeats.
const CURVE := [
	[1, 3, 2, 4],
	[4, 4, 2, 4],
	[9, 5, 2, 4],
	[16, 6, 2, 4],
	[24, 7, 2, 4],
]
## Solution length band for a level: [band_start(level), band_start(level + 1)].
const BAND_FIRST := 7
const BAND_SLOPE := 0.6
const BAND_CAP := 25  # longest band the last curve row reaches reliably
## Tide Pools flags (design/brief.md): creatures buried in sand and a locked tide gate.
const HIDDEN_FROM := 21  # 1 buried item per filled pool
const HIDDEN_DEEP_FROM := 41  # 2 buried items per filled pool
const GATE_FROM := 36  # one extra empty pool behind a tide gate; solvable while closed
const MAX_ATTEMPTS := 200
const BUDGET := 20000

static var _cache := {}


static func params(level: int) -> Dictionary:
	var row: Array = CURVE[0]
	for r in CURVE:
		if level >= r[0]:
			row = r
	return {"colors": row[1], "empties": row[2], "capacity": row[3]}


static func band_start(level: int) -> int:
	return mini(BAND_FIRST + int(floor(BAND_SLOPE * (level - 1))), BAND_CAP)


## {"containers", "capacity", "steps", "nodes", "branching", "attempts"} for a level.
static func generate(level: int) -> Dictionary:
	if _cache.has(level):
		return _cache[level]
	var p := params(level)
	var rng := RandomNumberGenerator.new()
	var low := band_start(level)
	var high := band_start(level + 1)
	var best := {}
	for attempt in MAX_ATTEMPTS:
		rng.seed = hash(["sort-level", level, attempt])
		var containers := deal(p.colors, p.empties, p.capacity, rng)
		if trivial(containers, p.capacity):
			continue
		var locked := _filled(containers.size(), false)
		if level >= GATE_FROM:
			containers.append([])
			locked.append(true)
		var state := {"containers": containers, "capacity": p.capacity, "locked": locked}
		var solution := Solver.solve(state, BUDGET)
		if not solution.solved:
			continue
		var steps: int = solution.moves.size()
		var level_data := {"containers": containers, "capacity": p.capacity, "steps": steps,
				"nodes": solution.nodes, "branching": branching(state, solution.moves),
				"attempts": attempt + 1, "locked": locked,
				"hidden": hidden_counts(containers, level)}
		if steps >= low and steps <= high:
			best = level_data
			break
		# Keep the closest result in case no attempt lands in the band.
		if best.is_empty() or _distance(steps, low, high) < _distance(best.steps, low, high):
			best = level_data
	_cache[level] = best
	return best


## Buried items per pool: none before HIDDEN_FROM; the top item always stays visible.
static func hidden_counts(containers: Array, level: int) -> Array:
	var depth := 2 if level >= HIDDEN_DEEP_FROM else (1 if level >= HIDDEN_FROM else 0)
	var counts := []
	for c in containers:
		counts.append(mini(depth, maxi(c.size() - 1, 0)))
	return counts


static func deal(colors: int, empties: int, capacity: int, rng: RandomNumberGenerator) -> Array:
	var items := []
	for c in colors:
		for i in capacity:
			items.append(c)
	for i in range(items.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = items[i]
		items[i] = items[j]
		items[j] = tmp
	var containers := []
	for t in colors:
		containers.append(items.slice(t * capacity, (t + 1) * capacity))
	for t in empties:
		containers.append([])
	return containers


## A start is trivial when a tube is already sorted or a tube holds a run of capacity - 1.
static func trivial(containers: Array, capacity: int) -> bool:
	for c in containers:
		if c.is_empty():
			continue
		var run := 1
		for i in range(1, c.size()):
			run = run + 1 if c[i] == c[i - 1] else 1
			if run >= capacity - 1:
				return true
	return false


## Mean number of legal moves along the solution (how many choices the player faces).
static func branching(state: Dictionary, moves: Array) -> float:
	var containers: Array = state.containers.duplicate(true)
	var total := 0
	for move in moves:
		var n := containers.size()
		for a in n:
			for b in n:
				if Solver.amount(containers, state.capacity, state.locked, a, b) > 0:
					total += 1
		var amt := Solver.amount(containers, state.capacity, state.locked, move.x, move.y)
		for i in amt:
			containers[move.y].append(containers[move.x].pop_back())
	return float(total) / maxi(moves.size(), 1)


static func _filled(n: int, value: Variant) -> Array:
	var a := []
	a.resize(n)
	a.fill(value)
	return a


static func _distance(steps: int, low: int, high: int) -> int:
	return maxi(low - steps, steps - high) if steps < low or steps > high else 0
