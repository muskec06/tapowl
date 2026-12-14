# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen: displays the rules state and forwards button presses to the rules.
extends Control

const Rules := preload("res://rules/rules.gd")

var rules := Rules.new()
var level := 1
var state: Dictionary
var value_label: Label
var action_buttons := {}


func _ready() -> void:
	level = int(Flow.params.get("level", 1))
	state = rules.new_game(level, level)
	Analytics.level_start(level)
	var box := UI.screen_root(self)
	box.add_child(UI.button(tr("MENU"), func(): Flow.goto("menu")))
	box.add_child(UI.label(tr("LEVEL_N") % level, "large", true))
	value_label = UI.label("", "title")
	box.add_child(value_label)
	box.add_child(UI.label(tr("GOAL"), "body", true))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(row)
	for action in Rules.ACTIONS:
		var b := UI.button("+%d" % action, _on_action.bind(action))
		b.custom_minimum_size.x = UI.min_touch * 1.5
		row.add_child(b)
		action_buttons[action] = b
	box.add_child(UI.button(tr("HINT"), func():
		Ads.offer_rewarded(self, "hint", func():
			UI.toast(self, tr("HINT_TEXT") % rules.hint(state)))))
	box.add_child(UI.button(tr("HELP"), func():
		UI.popup(self, tr("HELP"), tr("HOW"), [[tr("KIT_OK"), null]])))
	_refresh()


func _on_action(action: int) -> void:
	state = rules.apply(state, action)
	_refresh()
	Feel.pop(value_label)
	Audio.play("pop")
	if rules.is_done(state):
		var result: Dictionary = rules.result(state)
		if result.won:
			Save.record_level(level, 3)
			Feel.particles("burst", self, value_label.get_global_rect().get_center())
			Feel.haptic("medium")
			Audio.play("success", 0.0)
		else:
			Feel.shake(value_label)
			Feel.screen_shake(0.6)
			Feel.haptic("heavy")
			Audio.play("fail", 0.0)
		Analytics.level_end(level, result.won, result.steps)
		await get_tree().create_timer(0.5).timeout
		if result.won:
			await Ads.on_level_end(level)
		Flow.goto("result", {"level": level, "won": result.won, "steps": result.steps})


func _refresh() -> void:
	value_label.text = "%d / %d" % [state.value, state.target]
	var target := onboarding_target()
	if target != null:
		target.grab_focus()  # the focus border is the level 1 hint


## The control the on-screen hint points at (level 1 shows the best move), else null.
func onboarding_target() -> Control:
	if level != 1 or rules.is_done(state):
		return null
	return action_buttons.get(rules.hint(state))
