# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen (greybox until phase-1/09): tubes as columns of colored blocks. Tap a
# tube to select it, tap another to move. Displays rules state and forwards input only.
extends Control

const Rules := preload("res://rules/rules.gd")
const COLORS := ["#ef6f6c", "#7cd992", "#5aa9e6", "#ffd166", "#c792ea", "#f7a072",
		"#4ecdc4", "#f78fb3"]
const HIDDEN_COLOR := "#55607a"

var rules := Rules.new()
var level := 1
var state: Dictionary
var selected := -1
var tubes: HBoxContainer


func _ready() -> void:
	level = int(Flow.params.get("level", 1))
	state = rules.new_game(level, level)
	Analytics.level_start(level)
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("LEVEL_N") % level, "large", true))
	box.add_child(UI.label(tr("GOAL"), "body", true))
	tubes = HBoxContainer.new()
	tubes.alignment = BoxContainer.ALIGNMENT_CENTER
	tubes.add_theme_constant_override("separation", int(8 * UI.px))
	box.add_child(tubes)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(row)
	row.add_child(UI.button(tr("HINT"), func():
		Ads.offer_rewarded(self, "hint", func():
			var move: Variant = rules.hint(state)
			if move != null:
				UI.toast(self, tr("HINT_TEXT") % [move.x + 1, move.y + 1]))))
	row.add_child(UI.button(tr("HELP"), func():
		UI.popup(self, tr("HELP"), tr("HOW"), [[tr("KIT_OK"), null]])))
	_refresh()


func _on_tube(index: int) -> void:
	if selected < 0:
		if not state.containers[index].is_empty():
			selected = index
			Audio.play("tap")
		_refresh()
		return
	var from := selected
	selected = -1
	if rules.move_amount(state, from, index) == 0:
		Feel.shake(tubes.get_child(index))
		_refresh()
		return
	state = rules.apply(state, Vector2i(from, index))
	_refresh()
	Feel.pop(tubes.get_child(index))
	Audio.play("pop")
	if rules.is_done(state):
		_finish()


func _finish() -> void:
	var result: Dictionary = rules.result(state)
	if result.won:
		Save.record_level(level, 3)
		Feel.particles("burst", self, tubes.get_global_rect().get_center())
		Feel.haptic("medium")
		Audio.play("success", 0.0)
	else:
		Feel.screen_shake(0.6)
		Feel.haptic("heavy")
		Audio.play("fail", 0.0)
	Analytics.level_end(level, result.won, result.steps)
	await get_tree().create_timer(0.5).timeout
	if result.won:
		await Ads.on_level_end(level)
	Flow.goto("result", {"level": level, "won": result.won, "steps": result.steps})


func _refresh() -> void:
	for child in tubes.get_children():
		child.queue_free()
	var width := UI.min_touch
	var cell := int(UI.min_touch * 0.75)
	for i in state.containers.size():
		var tube := Button.new()
		tube.custom_minimum_size = Vector2(width, cell * state.capacity + 12 * UI.px)
		tube.toggle_mode = true
		tube.button_pressed = i == selected
		tube.disabled = state.locked[i]
		tube.pressed.connect(_on_tube.bind(i))
		var col := VBoxContainer.new()
		col.alignment = BoxContainer.ALIGNMENT_END
		col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		col.offset_bottom = -6 * UI.px
		col.mouse_filter = Control.MOUSE_FILTER_IGNORE
		col.add_theme_constant_override("separation", int(2 * UI.px))
		tube.add_child(col)
		var shown: Array = rules.visible_items(state, i)
		for j in range(shown.size() - 1, -1, -1):
			var block := ColorRect.new()
			block.custom_minimum_size = Vector2(width - 12 * UI.px, cell - 2 * UI.px)
			block.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			block.color = Color(HIDDEN_COLOR if shown[j] < 0 else COLORS[shown[j] % COLORS.size()])
			block.mouse_filter = Control.MOUSE_FILTER_IGNORE
			col.add_child(block)
		tubes.add_child(tube)
