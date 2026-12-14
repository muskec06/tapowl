# SPDX-License-Identifier: AGPL-3.0-or-later
# Prints one "LEVEL {json}" line per generated level, for tools/levels.py.
# godot --headless --path project --script res://addons/tapowl_kit/bridge/levels_dump.gd -- --count N
# Needs res://rules/generator.gd with generate(level) and params(level).
extends SceneTree


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var count := 30
	var i := args.find("--count")
	if i >= 0 and i + 1 < args.size():
		count = int(args[i + 1])
	var generator: Script = load("res://rules/generator.gd")
	for level in range(1, count + 1):
		var gen: Dictionary = generator.generate(level)
		var p: Dictionary = generator.params(level)
		print("LEVEL " + JSON.stringify({"level": level, "colors": p.colors,
				"tubes": gen.containers.size(), "capacity": gen.capacity, "steps": gen.steps,
				"branching": snappedf(gen.branching, 0.1), "nodes": gen.nodes,
				"attempts": gen.attempts}))
	quit()
