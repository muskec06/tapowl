# SPDX-License-Identifier: AGPL-3.0-or-later
# Merge puzzle solver: iterative deepening depth-first search over merges (shortest
# solution first) with a transposition table per depth and a node budget. A branch is cut
# when the merges left cannot meet the goal. solve(state, budget) ->
# {solved, moves, nodes, reason}; moves are rules actions Vector2i(from, to).
extends RefCounted

const RULES_PATH := "res://rules/rules.gd"  # loaded at run time: rules.gd preloads this file


static func key(state: Dictionary) -> String:
	return var_to_str([state.cells, state.next, state.made, state.steps])


static func solve(state: Dictionary, budget := 40000) -> Dictionary:
	var rules: RefCounted = load(RULES_PATH).new()
	var ctx := {"rules": rules, "nodes": 0, "budget": budget, "moves": [], "seen": {}}
	if rules.is_won(state):
		return {"solved": true, "moves": [], "nodes": 0, "reason": ""}
	for depth in range(1, rules.moves_left(state) + 1):
		ctx.seen = {}
		if _search(ctx, state, depth):
			return {"solved": true, "moves": ctx.moves, "nodes": ctx.nodes, "reason": ""}
		if ctx.nodes >= budget:
			return {"solved": false, "moves": [], "nodes": ctx.nodes, "reason": "budget"}
	return {"solved": false, "moves": [], "nodes": ctx.nodes, "reason": "unsolvable"}


static func _search(ctx: Dictionary, state: Dictionary, depth: int) -> bool:
	var rules: RefCounted = ctx.rules
	if rules.is_won(state):
		return true
	if depth <= 0 or ctx.nodes >= ctx.budget or _short(state, depth):
		return false
	var k := key(state)
	if ctx.seen.get(k, -1) >= depth:
		return false
	ctx.seen[k] = depth
	for move in rules.legal_actions(state):
		ctx.nodes += 1
		ctx.moves.append(move)
		if _search(ctx, rules.apply(state, move), depth - 1):
			return true
		ctx.moves.pop_back()
		if ctx.nodes >= ctx.budget:
			return false
	return false


## True when `depth` merges cannot meet the goal: each goal tile still missing needs at
## least one merge, so the missing count may not exceed the merges left.
static func _short(state: Dictionary, depth: int) -> bool:
	var missing := 0
	for g in state.goal:
		missing += maxi(g[1] - int(state.made.get(g[0], 0)), 0)
	return missing > depth
