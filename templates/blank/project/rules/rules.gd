# SPDX-License-Identifier: AGPL-3.0-or-later
# Blank template rules: reach the target sum by adding 1 or 2 per move.
# Pure logic: no nodes, deterministic for a seed (D-002).
extends RefCounted

const ACTIONS := [1, 2]

var target := 0
var value := 0
var steps := 0


func _init(seed_value: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	target = rng.randi_range(5, 9)


func legal_actions() -> Array:
	return [] if is_over() else ACTIONS.filter(func(a): return value + a <= target)


func apply(action: int) -> bool:
	if not legal_actions().has(action):
		return false
	value += action
	steps += 1
	return true


func is_won() -> bool:
	return value == target


func is_over() -> bool:
	return is_won()
