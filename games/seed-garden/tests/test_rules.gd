# SPDX-License-Identifier: AGPL-3.0-or-later
# Rules test, run headless: godot --headless --path project --script <this file>
# Prints "RULES PASS" or the failures and exits non-zero.
extends SceneTree

const Garden := preload("res://rules/garden.gd")

const Rules := preload("res://rules/rules.gd")
const Solver := preload("res://rules/solver.gd")
const Levels := preload("res://rules/levels.gd")

var rules := Rules.new()
var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func spec(board: Array, queue: Array, goal: Array, moves: int) -> Dictionary:
	return rules.from_spec({"board": board, "queue": queue, "goal": goal, "moves": moves}, 0, 0)


func play_hints(state: Dictionary) -> Dictionary:
	for i in range(100):
		if rules.is_done(state):
			break
		var move: Variant = rules.hint(state)
		if move == null:
			break
		state = rules.apply(state, move)
	return state


func _init() -> void:
	# Determinism.
	check(rules.new_game(7, 5) == rules.new_game(7, 5), "same seed gives a different state")
	check(play_hints(rules.new_game(7, 5)) == play_hints(rules.new_game(7, 5)),
			"same seed gives a different run")
	# Parsing.
	var s := spec(["112", "1#2"], [3, 1], [[2, 2]], 5)
	check(s.width == 3 and s.height == 2, "size")
	check(s.cells == [1, 1, 2, 1, Rules.BLOCKED, 2], "cells")
	check(rules.next_tile(s) == 3 and rules.moves_left(s) == 5, "queue and limit")
	# Merges and illegal moves.
	check(rules.legal_actions(s).has(Vector2i(0, 1)) and rules.legal_actions(s).has(Vector2i(0, 3)),
			"adjacent equal tiles merge")
	check(not rules.legal_actions(s).has(Vector2i(1, 5)), "not adjacent")
	var m := rules.apply(s, Vector2i(0, 1))
	check(m.cells[1] == 2 and m.cells[0] == 3 and m.next == 1, "merge result and queue drop")
	check(m.made == {2: 1} and m.steps == 1, "made count")
	check(s.cells[0] == 1, "apply must not mutate")
	check(rules.apply(s, Vector2i(1, 5)) == s, "illegal action changed the state")
	check(rules.apply(s, Vector2i(3, 5)) == s, "unequal tiles must not merge")
	check(rules.apply(spec(["1.1"], [], [[2, 1]], 2), Vector2i(1, 0)).steps == 0,
			"an empty cell must not merge")
	check(rules.apply(s, 3) == s, "malformed action changed the state")
	var drained := spec(["11"], [], [[3, 1]], 3)
	check(rules.apply(drained, Vector2i(0, 1)).cells == [0, 2], "empty queue leaves the cell empty")
	# Undo.
	var two := rules.apply(m, Vector2i(1, 2))
	check(two.cells[2] == 3 and two.cells[1] == 1 and two.made == {2: 1, 3: 1},
			"second merge applied")
	check(rules.undo(two) == m, "undo returns the previous state")
	check(rules.undo(rules.undo(two)) == s, "undo twice returns the start")
	check(rules.undo(s) == s, "undo at the start changes nothing")
	# Win, limit and dead end.
	var w := spec(["11", ".."], [], [[2, 1]], 2)
	var won := rules.apply(w, Vector2i(0, 1))
	check(rules.is_won(won) and rules.is_done(won) and rules.result(won).won, "win detection")
	check(rules.legal_actions(won).is_empty(), "no actions after a win")
	var stuck := spec(["12"], [], [[2, 1]], 3)
	check(rules.is_done(stuck) and not rules.result(stuck).won, "no merge left loses")
	var tight := spec(["11", "11"], [], [[3, 1]], 2)
	var end := rules.apply(rules.apply(tight, Vector2i(0, 1)), Vector2i(2, 3))
	check(rules.is_done(end) and not rules.result(end).won, "move limit loses")
	# Stars.
	var par := rules.from_spec(Levels.LEVELS[2], 0, 3)
	par.par = 3
	var best := play_hints(par)
	check(rules.result(best).stars == 3, "par play earns 3 stars")
	var slow := best.duplicate(true)
	slow.steps = 9
	check(rules.result(slow).stars == 1, "slow play earns 1 star")
	check(rules.result(stuck).stars == 0, "a loss earns no stars")
	# Solver.
	var none := Solver.solve(stuck)
	check(not none.solved and none.reason == "unsolvable", "solver must report unsolvable")
	check(not Solver.solve(tight).solved, "solver respects the move limit")
	var hard := rules.from_spec(Levels.LEVELS[-1], 0, 0)
	var tiny := Solver.solve(hard, 2)
	check(not tiny.solved and tiny.reason == "budget", "solver must respect the budget")
	for level in range(1, Levels.LEVELS.size() + 1):
		var start := rules.from_spec(Levels.LEVELS[level - 1], 0, level)
		var solution := Solver.solve(start)
		check(solution.solved, "solver failed level %d (%s)" % [level, solution.reason])
		var walk := start
		for move in solution.moves:
			walk = rules.apply(walk, move)
		check(rules.is_won(walk), "solution does not win level %d" % level)
		check(rules.result(play_hints(start)).won, "hint play lost level %d" % level)
	# Generator: deterministic, proven, in band, steps never drop.
	var Generator: GDScript = load("res://rules/generator.gd")
	check(Generator.generate(7) == Generator.generate(7), "generator is not deterministic")
	var last := 0
	for level in range(1, 31):
		var gen: Dictionary = Generator.generate(level)
		check(not gen.is_empty(), "no level %d" % level)
		if gen.is_empty():
			continue
		check(gen.steps >= Generator.band_start(level)
				and gen.steps <= Generator.band_start(level + 1), "level %d off band" % level)
		check(gen.steps >= last, "steps drop at level %d" % level)
		check(gen.moves == gen.steps + Generator.params(level).slack, "move limit level %d" % level)
		check(Garden.goal_stage(level) == gen.goal[0][0], "garden table level %d" % level)
		last = gen.steps
		if level % 6 == 1:
			var played := play_hints(rules.new_game(1, level))
			check(rules.result(played).won and played.steps == gen.steps, "hint play level %d" % level)
	if failures.is_empty():
		print("RULES PASS")
	else:
		for f in failures:
			printerr("RULES FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
