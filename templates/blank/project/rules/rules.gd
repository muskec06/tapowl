# SPDX-License-Identifier: AGPL-3.0-or-later
# Blank template rules: add 1, 2 or 3 per move and land exactly on the target.
# Going past the target loses. Pure logic on plain dictionaries, deterministic per
# seed (D-002). Contract: kit/README.md "Rules contract".
extends RefCounted

const ACTIONS := [1, 2, 3]


func new_game(seed_value: int, level: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed_value, level])
	return {"target": rng.randi_range(5, 9) + 2 * level, "value": 0, "steps": 0}


func legal_actions(state: Dictionary) -> Array:
	return [] if is_done(state) else ACTIONS.duplicate()


func apply(state: Dictionary, action: int) -> Dictionary:
	var next := state.duplicate()
	if legal_actions(state).has(action):
		next.value += action
		next.steps += 1
	return next


func is_done(state: Dictionary) -> bool:
	return state.value >= state.target


func result(state: Dictionary) -> Dictionary:
	var won: bool = state.value == state.target
	return {"won": won, "steps": state.steps, "score": state.target if won else 0}


func hint(state: Dictionary) -> Variant:
	var left: int = state.target - state.value
	return null if left <= 0 else mini(left, ACTIONS.back())
