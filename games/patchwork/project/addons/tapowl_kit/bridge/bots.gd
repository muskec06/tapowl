# SPDX-License-Identifier: AGPL-3.0-or-later
# Bots for the headless runner. Each returns an action from legal_actions, or null to pass.
extends RefCounted

const NAMES := ["random", "idle", "greedy"]


static func choose(bot: String, rules: Object, state: Dictionary, rng: RandomNumberGenerator) -> Variant:
	var actions: Array = rules.legal_actions(state)
	if actions.is_empty():
		return null
	match bot:
		"idle":
			return null
		"greedy":
			if rules.has_method("hint"):
				var hinted: Variant = rules.hint(state)
				if hinted != null and actions.has(hinted):
					return hinted
			return actions[0]
		_:
			return actions[rng.randi_range(0, actions.size() - 1)]
