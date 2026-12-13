# SPDX-License-Identifier: AGPL-3.0-or-later
# Rules test, run headless: godot --headless --path project --script <this file>
# Prints "RULES PASS" or the failures and exits non-zero.
extends SceneTree

const Rules := preload("res://rules/rules.gd")

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func play(seed_value: int) -> Array:
	var rules := Rules.new(seed_value)
	var moves := []
	while not rules.is_over():
		var action: int = rules.legal_actions().back()
		check(rules.apply(action), "legal action %d rejected" % action)
		moves.append(action)
		if moves.size() > 20:
			check(false, "game did not end")
			break
	check(rules.is_won(), "greedy bot did not win seed %d" % seed_value)
	return moves


func _init() -> void:
	check(play(7) == play(7), "same seed gives a different run")
	var rules := Rules.new(3)
	check(not rules.apply(5), "illegal action accepted")
	for s in range(20):
		play(s)
	if failures.is_empty():
		print("RULES PASS")
	else:
		for f in failures:
			printerr("RULES FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
