# SPDX-License-Identifier: AGPL-3.0-or-later
# Headless playtest runner. Plays N episodes of a game's rules with a named bot and
# prints one line: PLAYTEST {"bot":..,"episodes":..,"wins":..,"avg_steps":..,"timeouts":..,"trace":..}
# trace: a hash of every state the bots saw, so two runs differ when any state differs.
# Usage: godot --headless --path project --script res://addons/tapowl_kit/bridge/runner.gd \
#        -- --bot random --episodes 50 --seed 1 --level 1 --max-steps 500 [--rules res://rules/rules.gd]
extends SceneTree

const Bots := preload("res://addons/tapowl_kit/bridge/bots.gd")


func _init() -> void:
	var opts := {"bot": "random", "episodes": "10", "seed": "1", "level": "1",
			"max-steps": "500", "rules": "res://rules/rules.gd"}
	var args := OS.get_cmdline_user_args()
	for i in range(0, args.size() - 1, 2):
		opts[args[i].trim_prefix("--")] = args[i + 1]
	if not Bots.NAMES.has(opts.bot):
		printerr("ERROR: unknown bot %s" % opts.bot)
		quit(2)
		return
	var script: Script = load(opts.rules)
	if script == null:
		printerr("ERROR: cannot load rules %s" % opts.rules)
		quit(2)
		return
	var rules: Object = script.new()
	var episodes := int(opts.episodes)
	var max_steps := int(opts["max-steps"])
	var wins := 0
	var timeouts := 0
	var total_steps := 0
	var trace := 0
	for e in range(episodes):
		var episode_seed := int(opts.seed) + e
		var rng := RandomNumberGenerator.new()
		rng.seed = hash([episode_seed, opts.bot])
		var state: Dictionary = rules.new_game(episode_seed, int(opts.level))
		var steps := 0
		trace = hash([trace, JSON.stringify(state)])
		while not rules.is_done(state) and steps < max_steps:
			var action: Variant = Bots.choose(opts.bot, rules, state, rng)
			steps += 1
			if action != null:
				state = rules.apply(state, action)
			trace = hash([trace, JSON.stringify(state)])
		var result: Dictionary = rules.result(state)
		if not rules.is_done(state):
			timeouts += 1
		elif result.get("won", false):
			wins += 1
		total_steps += steps
	var line := {"bot": opts.bot, "episodes": episodes, "wins": wins,
			"avg_steps": snappedf(float(total_steps) / max(episodes, 1), 0.01),
			"timeouts": timeouts, "trace": trace}
	print("PLAYTEST " + JSON.stringify(line))
	quit(0)
