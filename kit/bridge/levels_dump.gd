# SPDX-License-Identifier: AGPL-3.0-or-later
# Prints one "LEVEL {json}" line per generated level, for tools/levels.py.
# godot --headless --path project --script res://addons/tapowl_kit/bridge/levels_dump.gd -- --count N
# Needs res://rules/generator.gd with static generate(level) (a Dictionary with "steps").
# A static summary(level, generated) gives the row; without it the row is the level plus
# the scalar values of params(level) (when present) and of the generated dictionary.
extends SceneTree


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var count := 30
	var i := args.find("--count")
	if i >= 0 and i + 1 < args.size():
		count = int(args[i + 1])
	var generator: Script = load("res://rules/generator.gd")
	var methods := {}
	for m in generator.get_script_method_list():
		methods[m.name] = true
	for level in range(1, count + 1):
		var gen: Dictionary = generator.generate(level)
		var row := {"level": level}
		if methods.has("summary"):
			row.merge(generator.summary(level, gen))
		else:
			if methods.has("params"):
				_scalars(row, generator.params(level))
			_scalars(row, gen)
		print("LEVEL " + JSON.stringify(row, "", false))
	quit()


func _scalars(row: Dictionary, values: Dictionary) -> void:
	for key in values:
		var v: Variant = values[key]
		if v is int or v is String or v is bool:
			row[key] = v
		elif v is float:
			row[key] = snappedf(v, 0.1)
