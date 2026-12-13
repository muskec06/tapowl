# SPDX-License-Identifier: AGPL-3.0-or-later
# Rules test, run headless: godot --headless --path project --script <this file>
# Prints "RULES PASS" or the failures and exits non-zero.
extends SceneTree

const Rules := preload("res://rules/rules.gd")

var rules := Rules.new()
var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func play_hints(seed_value: int, level: int) -> Dictionary:
	var state := rules.new_game(seed_value, level)
	for i in range(100):
		if rules.is_done(state):
			break
		state = rules.apply(state, rules.hint(state))
	return state


func _init() -> void:
	check(rules.new_game(7, 1) == rules.new_game(7, 1), "same seed gives a different state")
	check(play_hints(7, 2) == play_hints(7, 2), "same seed gives a different run")
	var start := rules.new_game(3, 1)
	check(rules.apply(start, 5) == start, "illegal action changed the state")
	check(rules.apply(start, 1).value == 1 and start.value == 0, "apply must not mutate")
	var over := start.duplicate()
	over.value = over.target + 1
	check(rules.is_done(over) and not rules.result(over).won, "overshoot must lose")
	check(rules.legal_actions(over).is_empty(), "no actions after the end")
	for s in range(20):
		for level in [1, 3]:
			var end := play_hints(s, level)
			check(rules.result(end).won, "hint play lost seed %d level %d" % [s, level])
	if failures.is_empty():
		print("RULES PASS")
	else:
		for f in failures:
			printerr("RULES FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
