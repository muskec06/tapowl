# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit audio test: godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_audio.gd
extends SceneTree

const Synth := preload("res://addons/tapowl_kit/audio/synth.gd")
const OGG := "res://audio/kit_test.ogg"

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Audio") or not root.has_node("Save"):
		await process_frame
	var audio: Node = root.get_node("Audio")
	var save: Node = root.get_node("Save")
	audio.set_sound_enabled(true)
	audio.set_music_enabled(true)
	for bus in ["Music", "SFX"]:
		check(AudioServer.get_bus_index(bus) > 0, "bus %s exists" % bus)

	for preset in Synth.PRESETS:
		var wav: AudioStreamWAV = Synth.make(preset)
		check(wav.get_length() > 0.02 and wav.get_length() < 0.6, "synth %s length" % preset)

	var p: AudioStreamPlayer = audio.play("tap", 0.1)
	check(p != null and p.playing and p.bus == "SFX", "tap plays on SFX")
	check(p.pitch_scale >= 0.9 and p.pitch_scale <= 1.1, "pitch jitter bounded")
	for i in 20:
		audio.play("pop")
	var players := audio.find_children("*", "AudioStreamPlayer", false, false)
	check(players.size() == audio.POOL_SIZE + 2, "pool does not grow")

	check(audio.play("nope") == null and audio.play("nope") == null, "unknown sound is null")
	check(audio.warned.has("sfx:nope"), "unknown sound warned")
	audio.table.sfx["gone"] = "res://audio/missing.ogg"
	check(audio.play("gone") == null and audio.warned.has("sfx:gone"), "missing file is null")
	audio.table.sfx["tap"] = "res://audio/missing.ogg"
	audio._cache.clear()
	var fallback: AudioStream = audio.stream_for("sfx", "tap")
	check(fallback is AudioStreamWAV and audio.warned.has("sfx:tap"), "missing game file uses the kit synth")
	if ResourceLoader.exists(OGG):  # put there by tools/test_kit.py when ffmpeg exists
		audio.table.sfx["ogg"] = OGG
		audio.table.music["ogg"] = OGG
		var player: AudioStreamPlayer = audio.play("ogg")
		check(player != null and player.stream is AudioStreamOggVorbis, "OGG sound plays")
		var music: AudioStreamOggVorbis = audio.stream_for("music", "ogg", true) as AudioStreamOggVorbis
		check(music != null and music.loop and not player.stream.loop, "OGG music loops")
		print("KIT AUDIO OGG checked")

	audio.set_sound_enabled(false)
	check(audio.play("tap") == null, "muted sound plays nothing")
	check(AudioServer.is_bus_mute(AudioServer.get_bus_index("SFX")), "SFX bus muted")
	check(save.setting("sound") == false, "mute saved")
	audio.set_sound_enabled(true)

	audio.table.music["a"] = "synth:success"
	audio.table.music["b"] = "synth:fail"
	audio.play_music("a", 0.05)
	await create_timer(0.2).timeout
	audio.play_music("b", 0.05)
	await create_timer(0.3).timeout
	check(audio.current_music() == "b", "music switched")
	var playing: Array = audio._music.filter(func(m): return m.playing)
	check(playing.size() == 1 and playing[0].stream.loop_mode == AudioStreamWAV.LOOP_FORWARD,
			"crossfade leaves one looping track")

	audio.unlocked = false
	audio.play_music("a", 0.05)
	check(audio.current_music() == "b" and audio.play("tap") == null, "locked audio waits")
	var click := InputEventMouseButton.new()
	click.pressed = true
	audio._input(click)
	check(audio.unlocked and audio.current_music() == "a", "first input unlocks and starts music")
	audio.stop_music(0.05)
	await create_timer(0.2).timeout
	check(audio._music.all(func(m): return not m.playing), "music stopped")

	if failures.is_empty():
		print("KIT AUDIO PASS")
	else:
		for f in failures:
			printerr("KIT AUDIO FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
