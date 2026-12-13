# SPDX-License-Identifier: AGPL-3.0-or-later
# Result screen: won or lost, then next/retry or back to the menu.
extends Control

var label := Label.new()
var again := Button.new()
var level := 1


func _ready() -> void:
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var box := VBoxContainer.new()
	center.add_child(box)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(label)
	again.custom_minimum_size = Vector2(240, 96)
	again.pressed.connect(func(): Flow.goto("level", {"level": level}))
	box.add_child(again)
	var menu := Button.new()
	menu.text = tr("MENU")
	menu.custom_minimum_size = Vector2(240, 96)
	menu.pressed.connect(func(): Flow.goto("menu"))
	box.add_child(menu)
	var params := Flow.params
	var won: bool = params.get("won", false)
	level = int(params.get("level", 1)) + (1 if won else 0)
	label.text = tr("WON" if won else "LOST")
	again.text = tr("NEXT" if won else "RETRY")
