# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title and a play button that continues from the saved level.
extends Control


func _ready() -> void:
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var box := VBoxContainer.new()
	center.add_child(box)
	var title := Label.new()
	title.text = tr("TITLE")
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	var play := Button.new()
	play.text = tr("PLAY")
	play.custom_minimum_size = Vector2(240, 96)
	play.pressed.connect(func(): Flow.goto("level", {"level": int(Save.data.progress.last_level)}))
	box.add_child(play)
