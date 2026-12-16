# SPDX-License-Identifier: AGPL-3.0-or-later
# Audio (autoload): Music/SFX buses, pooled SFX, music crossfade, mute settings.
# Names resolve through kit/audio/sounds.json overlaid by res://audio/sounds.json; game
# entries are res:// OGG files (tools/audio.py) or synth:<preset>.
# On the web nothing plays before the first input (browser autoplay rule).
extends Node

const Synth := preload("res://addons/tapowl_kit/audio/synth.gd")
const KIT_TABLE := "res://addons/tapowl_kit/audio/sounds.json"
const GAME_TABLE := "res://audio/sounds.json"
const POOL_SIZE := 8
const SFX_DB := -6.0
const MUSIC_DB := -10.0

var table := {"sfx": {}, "music": {}}
var kit_table := {"sfx": {}, "music": {}}  # kit defaults: fallback when a game file fails
var unlocked := true
var warned := {}
var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _music: Array[AudioStreamPlayer] = []
var _music_name := ""
var _pending_music := ""
var _cache := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus) < 0:
			AudioServer.add_bus()
			var index := AudioServer.bus_count - 1
			AudioServer.set_bus_name(index, bus)
			AudioServer.set_bus_send(index, "Master")
	for i in POOL_SIZE:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		p.volume_db = SFX_DB
		add_child(p)
		_pool.append(p)
	for i in 2:
		var m := AudioStreamPlayer.new()
		m.bus = "Music"
		m.volume_db = -80.0
		add_child(m)
		_music.append(m)
	table = load_table()
	unlocked = not OS.has_feature("web")
	_apply_mutes()


func load_table() -> Dictionary:
	var result := {"sfx": {}, "music": {}}
	for path in [KIT_TABLE, GAME_TABLE]:
		if not FileAccess.file_exists(path):
			continue
		var json := JSON.new()
		if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
			_warn_once(path, "audio: bad sound table %s" % path)
			continue
		for kind in result:
			var part: Variant = json.data.get(kind, {})
			if part is Dictionary:
				result[kind].merge(part, true)
				if path == KIT_TABLE:
					kit_table[kind] = part.duplicate()
	return result


func sound_enabled() -> bool:
	return _setting("sound")


func music_enabled() -> bool:
	return _setting("music")


func set_sound_enabled(on: bool) -> void:
	_set_setting("sound", on)
	_apply_mutes()


func set_music_enabled(on: bool) -> void:
	_set_setting("music", on)
	_apply_mutes()


## Plays a sound effect; returns the player, or null when muted, locked or missing.
func play(sound: String, pitch_jitter := 0.05) -> AudioStreamPlayer:
	if not sound_enabled() or not unlocked:
		return null
	var stream := stream_for("sfx", sound)
	if stream == null:
		return null
	var player := _free_player()
	player.stream = stream
	player.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	player.play()
	return player


## Crossfades to a music track; on the web it starts after the first input.
func play_music(track: String, fade := 1.0) -> void:
	if track == _music_name:
		return
	if not unlocked:
		_pending_music = track
		return
	var stream := stream_for("music", track, true)
	if stream == null:
		return
	_music_name = track
	var old := _music[0]
	var new := _music[1]
	_music.reverse()
	new.stream = stream
	new.volume_db = -80.0
	new.play()
	var t := create_tween().set_parallel()
	t.tween_property(new, "volume_db", MUSIC_DB, maxf(fade, 0.01))
	if old.playing:
		t.tween_property(old, "volume_db", -80.0, maxf(fade, 0.01))
		t.chain().tween_callback(old.stop)


func stop_music(fade := 0.5) -> void:
	_music_name = ""
	_pending_music = ""
	for m in _music:
		if m.playing:
			var t := create_tween()
			t.tween_property(m, "volume_db", -80.0, maxf(fade, 0.01))
			t.tween_callback(m.stop)


func current_music() -> String:
	return _music_name


## Resolves a name to a stream; logs a missing name or file once and returns null.
## A game entry that cannot load (e.g. a missing OGG) falls back to the kit default.
func stream_for(kind: String, sound: String, loop := false) -> AudioStream:
	var key := kind + ":" + sound
	if _cache.has(key):
		return _cache[key]
	var source: Variant = table.get(kind, {}).get(sound)
	if source == null:
		_warn_once(key, "audio: no %s named %s" % [kind, sound])
		return null
	var stream := _load_source(str(source), loop)
	if stream == null:
		var fallback: Variant = kit_table.get(kind, {}).get(sound)
		var usable := fallback != null and str(fallback) != str(source)
		_warn_once(key, "audio: cannot load %s for %s%s" % [source, key,
				" (kit default used)" if usable else ""])
		if usable:
			stream = _load_source(str(fallback), loop)
	if stream != null:
		_cache[key] = stream
	return stream


func _load_source(source: String, loop: bool) -> AudioStream:
	if source.begins_with("synth:"):
		var preset := source.trim_prefix("synth:")
		return Synth.make(preset, loop) if Synth.has(preset) else null
	if not ResourceLoader.exists(source):
		return null
	var stream := load(source) as AudioStream
	if stream is AudioStreamOggVorbis and loop:
		stream = stream.duplicate()
		stream.loop = true
	return stream


func _input(event: InputEvent) -> void:
	if unlocked:
		return
	if event is InputEventMouseButton or event is InputEventScreenTouch or event is InputEventKey:
		if event.is_pressed():
			unlock()


func unlock() -> void:
	unlocked = true
	if _pending_music != "":
		var track := _pending_music
		_pending_music = ""
		play_music(track)


func _free_player() -> AudioStreamPlayer:
	for p in _pool:
		if not p.playing:
			return p
	var p := _pool[_next]
	_next = (_next + 1) % _pool.size()
	return p


func _apply_mutes() -> void:
	AudioServer.set_bus_mute(AudioServer.get_bus_index("SFX"), not sound_enabled())
	AudioServer.set_bus_mute(AudioServer.get_bus_index("Music"), not music_enabled())


func _setting(key: String) -> bool:
	var save := get_node_or_null("/root/Save")
	return save == null or bool(save.setting(key))


func _set_setting(key: String, on: bool) -> void:
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.set_setting(key, on)


func _warn_once(key: String, message: String) -> void:
	if not warned.has(key):
		warned[key] = true
		push_warning(message)
