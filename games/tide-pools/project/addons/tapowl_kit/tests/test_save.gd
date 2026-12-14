# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit save test: godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_save.gd
extends SceneTree

const SaveScript := preload("res://addons/tapowl_kit/save/save.gd")
const PATH := "user://kit_test_save.json"

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func fresh() -> Node:
	var save: Node = SaveScript.new()
	save.path = PATH
	return save


func _init() -> void:
	for p in [PATH, PATH + ".bad", PATH + ".tmp"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(p))
	var save := fresh()
	check(save.load_data() == "new", "missing file gives new")
	check(save.setting("sound") == true, "default setting")
	save.record_level(3, 2)
	save.record_level(3, 1)
	check(save.level_stars(3) == 2, "best stars kept")
	check(not FileAccess.file_exists(PATH + ".tmp"), "tmp file left behind")

	var again := fresh()
	check(again.load_data() == "loaded", "existing file loads")
	check(again.level_stars(3) == 2 and int(again.data.progress.last_level) == 4, "progress persists")

	var newer := fresh()
	newer.version = 2
	newer.migrations = {1: func(d: Dictionary) -> Dictionary:
		d["coins"] = 10
		return d}
	check(newer.load_data() == "migrated", "older version migrates")
	check(int(newer.data.coins) == 10 and int(newer.data.version) == 2, "migration applied")

	var file := FileAccess.open(PATH, FileAccess.WRITE)
	file.store_string("{not json")
	file.close()
	var broken := fresh()
	check(broken.load_data() == "corrupt", "corrupt file detected")
	check(FileAccess.file_exists(PATH + ".bad"), "corrupt file kept as .bad")
	check(broken.level_stars(3) == 0, "corrupt file falls back to defaults")

	for node in [save, again, newer, broken]:
		node.free()
	if failures.is_empty():
		print("KIT SAVE PASS")
	else:
		for f in failures:
			printerr("KIT SAVE FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
