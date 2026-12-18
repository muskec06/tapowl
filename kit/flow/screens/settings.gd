# SPDX-License-Identifier: AGPL-3.0-or-later
# Default settings screen (a template may provide its own res://scenes/settings.tscn).
extends Control


func _ready() -> void:
	var box: VBoxContainer = UI.screen_root(self)
	box.add_child(UI.label(tr("KIT_SETTINGS"), "title"))
	_toggle(box, "KIT_SOUND", func(): return Audio.sound_enabled(),
			func(on): Audio.set_sound_enabled(on))
	_toggle(box, "KIT_MUSIC", func(): return Audio.music_enabled(),
			func(on): Audio.set_music_enabled(on))
	_toggle(box, "KIT_HAPTICS", func(): return bool(Save.setting("haptics")),
			func(on): Save.set_setting("haptics", on))
	var motion := UI.button("")
	motion.pressed.connect(func():
		Save.set_setting("reduce_motion", not bool(Save.setting("reduce_motion")))
		_motion_text(motion))
	_motion_text(motion)
	box.add_child(motion)
	var lang := UI.button(tr("KIT_LANGUAGE") % tr("KIT_LANG_NAME"),
			func(): I18n.set_locale(I18n.next_locale()))
	box.add_child(lang)
	if has_node("/root/Consent") and get_node("/root/Consent").privacy_options_required():
		var privacy := UI.button(tr("KIT_PRIVACY_OPTIONS"),
				func(): get_node("/root/Consent").open_privacy_options())
		privacy.name = "PrivacyOptions"
		box.add_child(privacy)
	box.add_child(UI.button(tr("KIT_BACK"), func(): Flow.back()))


func _toggle(box: Container, key: String, get_on: Callable, set_on: Callable) -> void:
	var b := UI.button("")
	var refresh := func(): b.text = tr(key + ("_ON" if get_on.call() else "_OFF"))
	b.pressed.connect(func():
		set_on.call(not get_on.call())
		refresh.call())
	refresh.call()
	box.add_child(b)


func _motion_text(b: Button) -> void:
	b.text = tr("KIT_MOTION_REDUCED" if Save.setting("reduce_motion") else "KIT_MOTION_FULL")
