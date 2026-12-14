# SPDX-License-Identifier: AGPL-3.0-or-later
# Rules test, run headless: godot --headless --path project --script <this file>
# Prints "RULES PASS" or the failures and exits non-zero.
extends SceneTree

const Rules := preload("res://rules/rules.gd")
const Solver := preload("res://rules/solver.gd")
const Levels := preload("res://rules/levels.gd")
const Generator := preload("res://rules/generator.gd")

var rules := Rules.new()
var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func custom(containers: Array, capacity := 4) -> Dictionary:
	var n := containers.size()
	var locked := []
	var hidden := []
	locked.resize(n)
	locked.fill(false)
	hidden.resize(n)
	hidden.fill(0)
	var start := {"containers": containers, "locked": locked, "hidden": hidden}
	var state := start.duplicate(true)
	state.merge({"capacity": capacity, "colors": 3, "level": 0, "steps": 0, "moves": [],
			"start": start.duplicate(true)})
	return state


func play_hints(state: Dictionary) -> Dictionary:
	for i in range(200):
		if rules.is_done(state):
			break
		state = rules.apply(state, rules.hint(state))
	return state


func _init() -> void:
	# Determinism.
	check(rules.new_game(7, 1) == rules.new_game(7, 1), "same seed gives a different state")
	check(rules.new_game(7, 2) != rules.new_game(8, 2), "seed does not relabel colors")
	check(play_hints(rules.new_game(7, 2)) == play_hints(rules.new_game(7, 2)),
			"same seed gives a different run")
	# Moves and illegal moves.
	var s := custom([[0, 1, 1], [1], [0, 0, 0, 0], []])
	check(rules.move_amount(s, 0, 1) == 2, "top run of 2 onto a matching top")
	check(rules.move_amount(s, 0, 3) == 2, "top run onto an empty tube")
	check(rules.move_amount(s, 1, 2) == 0, "onto a different color must be illegal")
	check(rules.move_amount(s, 3, 0) == 0, "from an empty tube must be illegal")
	check(rules.move_amount(s, 0, 2) == 0, "onto a full tube must be illegal")
	var moved := rules.apply(s, Vector2i(0, 1))
	check(moved.containers[0] == [0] and moved.containers[1] == [1, 1, 1], "move result")
	check(s.containers[0] == [0, 1, 1], "apply must not mutate")
	check(rules.apply(s, Vector2i(1, 2)) == s, "illegal action changed the state")
	check(rules.apply(s, 3) == s, "malformed action changed the state")
	var partial := custom([[1, 1, 1], [1, 1], [], []], 4)
	check(rules.move_amount(partial, 0, 1) == 2, "move is capped by free space")
	# Undo.
	var two := rules.apply(moved, Vector2i(0, 3))
	check(rules.undo(two) == moved, "undo returns the previous state")
	check(rules.undo(rules.undo(two)) == s, "undo twice returns the start")
	check(rules.undo(s) == s, "undo at the start changes nothing")
	# Win and dead end.
	var won := custom([[0, 0, 0, 0], [1, 1, 1, 1], []])
	check(rules.is_won(won) and rules.is_done(won) and rules.result(won).won, "win detection")
	check(rules.legal_actions(won).is_empty(), "no actions after a win")
	var stuck := custom([[0, 1], [1, 0]], 2)
	check(rules.is_done(stuck) and not rules.result(stuck).won, "dead end loses")
	# Locked and hidden flags.
	var lock := custom([[0, 1], [1, 0], []], 2)
	lock.locked[2] = true
	lock.start.locked[2] = true
	check(rules.legal_actions(lock).is_empty(), "locked tube must not take items")
	var opened := rules.unlock(lock, 2)
	check(not opened.locked[2] and not rules.legal_actions(opened).is_empty(), "unlock")
	var after := rules.apply(opened, Vector2i(0, 2))
	check(rules.undo(after) == opened, "undo keeps the unlock")
	var gate := custom([[0, 1], [1, 0], [], []], 2)
	gate.locked[3] = true
	gate.start.locked[3] = true
	var paid := rules.unlock(rules.apply(gate, Vector2i(0, 2)), 3)
	var back := rules.undo(paid)
	check(not back.locked[3] and back.containers == gate.containers and back.steps == 0,
			"undo after an unlock undoes the move and keeps the unlock")
	check(rules.undo(rules.unlock(gate, 3)).locked[3] == false, "undo never relocks")
	var hide := custom([[0, 1, 0, 1], [1, 0, 1, 0], [], []])
	hide.hidden[0] = 3
	check(rules.visible_items(hide, 0) == [-1, -1, -1, 1], "hidden items are masked")
	var shown := rules.apply(hide, Vector2i(0, 2))
	check(rules.visible_items(shown, 0) == [-1, -1, 0], "moving reveals the next item")
	# Solver.
	check(not Solver.solve(stuck).solved and Solver.solve(stuck).reason == "unsolvable",
			"solver must report unsolvable")
	var hard := rules.new_game(1, 3)
	var tiny := Solver.solve(hard, 1)
	check(not tiny.solved and tiny.reason == "budget", "solver must respect the budget")
	check(Solver.key([[0], [1]], [false, false]) == Solver.key([[1], [0]], [false, false]),
			"canonical key ignores tube order")
	for level in range(1, Levels.LEVELS.size() + 1):
		for seed_value in range(5):
			var start := rules.from_spec(Levels.LEVELS[level - 1], seed_value, level)
			var solution := Solver.solve(start)
			check(solution.solved, "solver failed level %d seed %d" % [level, seed_value])
			var walk := start
			for move in solution.moves:
				walk = rules.apply(walk, move)
			check(rules.is_won(walk), "solution does not win level %d" % level)
			check(rules.result(play_hints(start)).won,
					"hint play lost level %d seed %d" % [level, seed_value])
	# Stars and finished tubes.
	check(rules.complete_tubes(won) == [0, 1], "complete tubes")
	var par_game := rules.new_game(1, 1)
	var best := play_hints(par_game)
	check(rules.result(best).stars == 3, "par play earns 3 stars")
	var slow := best.duplicate(true)
	slow.steps = best.par * 2
	check(rules.result(slow).stars == 1, "slow play earns 1 star")
	check(rules.result(stuck).stars == 0, "a loss earns no stars")
	# Generator: deterministic, proven, in band, steps never drop, seed-independent.
	check(Generator.generate(4) == Generator.generate(4), "generator is not deterministic")
	var last := 0
	for level in range(1, 31):
		var gen := Generator.generate(level)
		var p := Generator.params(level)
		check(gen.containers.size() == p.colors + p.empties, "tube count level %d" % level)
		check(not Generator.trivial(gen.containers, gen.capacity), "trivial level %d" % level)
		check(gen.steps >= Generator.band_start(level)
				and gen.steps <= Generator.band_start(level + 1), "level %d off band" % level)
		check(gen.steps >= last, "steps drop at level %d" % level)
		last = gen.steps
		if level % 6 == 1:
			for seed_value in [1, 2]:
				var end := play_hints(rules.new_game(seed_value, level))
				check(rules.result(end).won and end.steps == gen.steps,
						"hint play level %d seed %d" % [level, seed_value])
	# Tide Pools flags: buried items from 21, tide gate from 36, solvable while closed.
	var plain := rules.new_game(3, Generator.HIDDEN_FROM - 1)
	check(plain.hidden.max() == 0 and not plain.locked.has(true), "no flags before 21")
	var buried := rules.new_game(3, Generator.HIDDEN_FROM)
	check(buried.hidden.max() == 1 and not buried.locked.has(true), "1 buried item at 21")
	check(rules.visible_items(buried, buried.hidden.find(1)).has(-1), "buried item is masked")
	check(rules.new_game(3, Generator.HIDDEN_DEEP_FROM).hidden.max() == 2, "2 buried at 41")
	for level in [Generator.GATE_FROM, 45, 60]:
		var gated := rules.new_game(5, level)
		var gates: int = gated.locked.count(true)
		check(gates == 1 and gated.containers[gated.locked.find(true)].is_empty(),
				"one empty tide gate at level %d" % level)
		var end := play_hints(gated)
		check(rules.result(end).won and end.locked.count(true) == 1,
				"level %d won with the gate closed" % level)
		check(end.steps == Generator.generate(level).steps, "hint path = par at %d" % level)
	if failures.is_empty():
		print("RULES PASS")
	else:
		for f in failures:
			printerr("RULES FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
