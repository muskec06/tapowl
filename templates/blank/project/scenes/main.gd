# SPDX-License-Identifier: AGPL-3.0-or-later
# Displays the rules state and forwards button presses to the rules.
extends Control

const Rules := preload("res://rules/rules.gd")

var rules: Rules
@onready var label: Label = $Label


func _ready() -> void:
	rules = Rules.new(1)
	for action in Rules.ACTIONS:
		var button := Button.new()
		button.text = "+%d" % action
		button.custom_minimum_size = Vector2(160, 96)
		button.pressed.connect(_on_action.bind(action))
		$Buttons.add_child(button)
	_refresh()


func _on_action(action: int) -> void:
	rules.apply(action)
	_refresh()


func _refresh() -> void:
	var text := "%s\n%d / %d" % [tr("TITLE"), rules.value, rules.target]
	label.text = text + ("\n" + tr("WON") if rules.is_won() else "")
