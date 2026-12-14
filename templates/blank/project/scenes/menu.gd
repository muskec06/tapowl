# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title and a play button that continues from the saved level.
extends Control


func _ready() -> void:
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("TITLE"), "title"))
	var level := int(Save.data.progress.last_level)
	box.add_child(UI.label("%s %d" % [tr("LEVEL"), level], "body", true))
	box.add_child(UI.button(tr("PLAY"), func(): Flow.goto("level", {"level": level})))
	var sound := UI.button("")
	sound.pressed.connect(func():
		Audio.set_sound_enabled(not Audio.sound_enabled())
		_sound_text(sound))
	_sound_text(sound)
	box.add_child(sound)


func _sound_text(button: Button) -> void:
	button.text = tr("SOUND_ON" if Audio.sound_enabled() else "SOUND_OFF")
