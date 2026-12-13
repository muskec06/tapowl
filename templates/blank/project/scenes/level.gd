# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen: displays the rules state and forwards button presses to the rules.
extends Control

const Rules := preload("res://rules/rules.gd")

var rules := Rules.new()
var level := 1
var state: Dictionary
var label := Label.new()


func _ready() -> void:
	label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	label.position.y = 200
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(label)
	var buttons := HBoxContainer.new()
	buttons.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	buttons.position.y -= 250
	add_child(buttons)
	for action in Rules.ACTIONS:
		var button := Button.new()
		button.text = "+%d" % action
		button.custom_minimum_size = Vector2(160, 96)
		button.pressed.connect(_on_action.bind(action))
		buttons.add_child(button)
	var params := Flow.params
	level = int(params.get("level", 1))
	state = rules.new_game(level, level)
	_refresh()


func _on_action(action: int) -> void:
	state = rules.apply(state, action)
	_refresh()
	if rules.is_done(state):
		var result: Dictionary = rules.result(state)
		if result.won:
			Save.record_level(level, 3)
		Flow.goto("result", {"level": level, "won": result.won, "steps": result.steps})


func _refresh() -> void:
	label.text = "%s %d\n%d / %d" % [tr("LEVEL"), level, state.value, state.target]
