# SPDX-License-Identifier: AGPL-3.0-or-later
# Save (autoload): versioned save data in user://save.json, atomic writes.
# Numbers read back from JSON are floats; use int() when reading counts.
extends Node

signal changed

const VERSION := 1

var path := "user://save.json"
var version := VERSION
# Migrations: from_version (int) -> Callable(data: Dictionary) -> Dictionary.
var migrations := {}
var data := {}
var last_status := ""


func _ready() -> void:
	load_data()


func defaults() -> Dictionary:
	return {
		"version": version,
		"settings": {"sound": true, "music": true, "haptics": true, "reduce_motion": false,
				"locale": ""},
		"progress": {"levels": {}, "last_level": 1},
		"stats": {"sessions": 0},
		"purchases": {"owned": {}, "payer": false},
		"consent": "unknown",
	}


## Load from path; return "new", "loaded", "migrated" or "corrupt".
func load_data() -> String:
	if not FileAccess.file_exists(path):
		data = defaults()
		last_status = "new"
		return last_status
	var json := JSON.new()
	var ok := json.parse(FileAccess.get_file_as_string(path)) == OK
	var parsed: Variant = json.data if ok else null
	if not parsed is Dictionary:
		DirAccess.rename_absolute(path, path + ".bad")
		push_warning("save: unreadable %s moved to .bad" % path)
		data = defaults()
		last_status = "corrupt"
		return last_status
	var from := int(parsed.get("version", 0))
	data = _fill(_migrate(parsed), defaults())
	last_status = "migrated" if from < version else "loaded"
	return last_status


func save_data() -> bool:
	var tmp := path + ".tmp"
	var file := FileAccess.open(tmp, FileAccess.WRITE)
	if file == null:
		push_warning("save: cannot write %s" % tmp)
		return false
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	if DirAccess.rename_absolute(tmp, path) != OK:
		push_warning("save: cannot replace %s" % path)
		return false
	changed.emit()
	return true


func setting(key: String) -> Variant:
	return data.settings.get(key)


func set_setting(key: String, value: Variant) -> void:
	data.settings[key] = value
	save_data()


func level_stars(level: int) -> int:
	return int(data.progress.levels.get(str(level), 0))


## Keep the best stars for a level and remember where the player is.
func record_level(level: int, stars: int) -> void:
	data.progress.levels[str(level)] = maxi(level_stars(level), stars)
	data.progress.last_level = maxi(int(data.progress.last_level), level + 1)
	save_data()


func _migrate(old: Dictionary) -> Dictionary:
	var current := old.duplicate(true)
	var from := int(current.get("version", 0))
	while from < version:
		if migrations.has(from):
			current = migrations[from].call(current)
		from += 1
		current["version"] = from
	return current


## Add keys missing in target from base (deep); target values win.
func _fill(target: Dictionary, base: Dictionary) -> Dictionary:
	for key in base:
		if not target.has(key):
			target[key] = base[key]
		elif target[key] is Dictionary and base[key] is Dictionary:
			_fill(target[key], base[key])
	return target
