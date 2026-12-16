# SPDX-License-Identifier: AGPL-3.0-or-later
# Rules test, run headless: godot --headless --path project --script <this file>
# Prints "RULES PASS" or the failures and exits non-zero.
extends SceneTree

const Rules := preload("res://rules/rules.gd")
const Solver := preload("res://rules/solver.gd")
const Levels := preload("res://rules/levels.gd")
const Shapes := preload("res://rules/shapes.gd")
const Generator := preload("res://rules/generator.gd")

var rules := Rules.new()
var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func spec(board: Array, pieces: Array, rotate := false) -> Dictionary:
	# Seed 0 level 0 keeps the given piece order only by chance; find pieces by shape.
	return rules.from_spec({"board": board, "pieces": pieces, "rotate": rotate}, 0, 0)


func index_of(state: Dictionary, rows: Array) -> int:
	return state.pieces.find(Shapes.parse(rows))


func play_hints(state: Dictionary) -> Dictionary:
	for i in range(200):
		if rules.is_done(state):
			break
		var move: Variant = rules.hint(state)
		if move == null:
			break
		state = rules.apply(state, move)
	return state


func _init() -> void:
	# Shapes.
	check(Shapes.parse([".#", "##"]) == [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)],
			"parse and sort cells")
	check(Shapes.rotated(Shapes.parse(["###"]), 1) == Shapes.parse(["#", "#", "#"]), "rotate")
	check(Shapes.orientations(Shapes.parse(["##", "##"]), true) == [0], "square has one turn")
	check(Shapes.orientations(Shapes.parse(["###"]), true).size() == 2, "bar has two turns")
	check(Shapes.orientations(Shapes.parse(["###", ".#."]), true).size() == 4, "T has four")
	check(Shapes.orientations(Shapes.parse(["###", ".#."]), false) == [0], "rotation off")
	# Determinism.
	check(rules.new_game(7, 4) == rules.new_game(7, 4), "same seed gives a different state")
	check(play_hints(rules.new_game(7, 5)) == play_hints(rules.new_game(7, 5)),
			"same seed gives a different run")
	# Placement and illegal moves.
	var s := spec(["###", "###"], [["##", "##"], ["#", "#"]])
	var sq := index_of(s, ["##", "##"])
	var bar := index_of(s, ["#", "#"])
	check(sq >= 0 and bar >= 0, "pieces parsed")
	var placed := rules.apply(s, Vector4i(sq, 0, 0, 0))
	check(placed.cells.count(sq) == 4 and placed.placed[sq] == Vector3i(0, 0, 0), "place")
	check(s.cells.count(Rules.EMPTY) == 6, "apply must not mutate")
	check(rules.apply(placed, Vector4i(bar, 1, 0, 0)) == placed, "overlap must be illegal")
	check(rules.apply(s, Vector4i(sq, 2, 0, 0)) == s, "outside the board must be illegal")
	check(rules.apply(s, Vector4i(bar, 0, 0, 1)) == s, "rotation off must be illegal")
	check(rules.apply(placed, Vector4i(sq, 1, 0, 0)) == placed, "placing twice must be illegal")
	check(rules.apply(s, Vector4i(sq, -1, -1, -1)) == s, "picking up an unplaced piece")
	check(rules.apply(s, Vector2i(0, 0)) == s, "malformed action changed the state")
	var holed := spec(["#.#", "###"], [["#", "#"], ["#", "#"], ["#"]])
	check(not rules.legal_actions(holed).has(Vector4i(index_of(holed, ["#"]), 1, 0, 0)),
			"a hole is not a cell")
	check(rules.legal_actions(placed).has(Vector4i(sq, -1, -1, -1)), "pick up is legal")
	var lifted := rules.apply(placed, Vector4i(sq, -1, -1, -1))
	check(lifted.cells == s.cells and lifted.placed == s.placed and lifted.steps == 2,
			"pick up frees the cells")
	var turn := spec(["###"], [["#", "#", "#"]], true)
	check(rules.legal_actions(turn) == [Vector4i(0, 0, 0, 1)], "rotation on: only the turned bar fits")
	# Undo.
	var two := rules.apply(placed, Vector4i(bar, 2, 0, 0))
	check(rules.undo(two) == placed, "undo returns the previous state")
	check(rules.undo(rules.undo(two)) == s, "undo twice returns the start")
	check(rules.undo(s) == s, "undo at the start changes nothing")
	check(rules.undo(lifted) == placed, "undo of a pick up puts the piece back")
	# Win.
	check(rules.is_won(two) and rules.is_done(two) and rules.result(two).won, "win detection")
	check(rules.legal_actions(two).is_empty(), "no actions after a win")
	check(not rules.is_done(placed) and not rules.result(placed).won, "not won while cells are free")
	# Stars.
	check(rules.result(two).stars == 3, "no pick up earns 3 stars")
	var slow := two.duplicate(true)
	slow.steps = 5
	check(rules.result(slow).stars == 1, "slow play earns 1 star")
	check(rules.result(placed).stars == 0, "unfinished earns no stars")
	# Hint picks up a blocking piece.
	var bad := spec(["####", "####"], [["###", "#.."], ["..#", "###"]])
	var a := index_of(bad, ["###", "#.."])
	var wrong := rules.apply(bad, Vector4i(a, 1, 0, 0))
	check(rules.hint(wrong) == Vector4i(a, -1, -1, -1), "hint lifts a blocking piece")
	check(rules.result(play_hints(wrong)).won, "hint play recovers from a wrong placement")
	# Solver.
	check(not Solver.solve(spec(["###"], [["##"], ["##"]])).solved, "area mismatch")
	check(not Solver.solve(spec(["##.", "#.#"], [["##"], ["#", "#"]])).solved,
			"a cut-off cell is unsolvable")
	var big := rules.from_spec(Levels.LEVELS[-1], 1, 0)
	check(not Solver.solve(big, 1).solved, "solver must respect the budget")
	for level in range(1, Levels.LEVELS.size() + 1):
		for seed_value in range(4):
			var start := rules.from_spec(Levels.LEVELS[level - 1], seed_value, level)
			var solution := Solver.solve(start)
			check(solution.solved, "solver failed level %d seed %d" % [level, seed_value])
			check(solution.moves.size() == start.pieces.size(), "one move per piece level %d" % level)
			var walk := start
			for move in solution.moves:
				walk = rules.apply(walk, move)
			check(rules.is_won(walk), "solution does not win level %d" % level)
			var end := play_hints(start)
			check(rules.result(end).won and rules.result(end).stars == 3,
					"hint play level %d seed %d" % [level, seed_value])
	# Generator: deterministic, proven, piece count by the curve and never dropping.
	check(Generator.generate(9) == Generator.generate(9), "generator is not deterministic")
	var beyond := Generator.generate(45)  # past the last curve row
	check(not beyond.is_empty() and beyond.pieces.size() == Generator.params(45).pieces,
			"no level past the curve")
	var last := 0
	var effort := {}
	for level in range(1, 31):
		var gen := Generator.generate(level)
		var p := Generator.params(level)
		check(not gen.is_empty(), "no level %d" % level)
		if gen.is_empty():
			continue
		check(gen.pieces.size() == p.pieces and gen.steps == p.pieces, "pieces level %d" % level)
		check(gen.board.size() == p.height and gen.board[0].length() == p.width,
				"board size level %d" % level)
		check("".join(gen.board).count(".") == p.holes, "holes level %d" % level)
		check(not Generator.trivial(gen.pieces), "trivial level %d" % level)
		check(gen.steps >= last, "steps drop at level %d" % level)
		last = gen.steps
		var row := Generator.row_index(level)
		effort[row] = effort.get(row, []) + [gen.backtracks]
		if level % 5 == 1:
			for seed_value in [1, 2]:
				var end := play_hints(rules.new_game(seed_value, level))
				check(rules.result(end).won and end.steps == gen.steps,
						"hint play level %d seed %d" % [level, seed_value])
	var rows := effort.keys()
	rows.sort()
	var first_row: Array = effort[rows[0]]
	var last_row: Array = effort[rows[-1]]
	check(last_row.max() > first_row.max(), "solver effort does not grow: %s" % [effort])
	if failures.is_empty():
		print("RULES PASS")
	else:
		for f in failures:
			printerr("RULES FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
