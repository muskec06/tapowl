# SPDX-License-Identifier: AGPL-3.0-or-later
# Result screen: stars, steps, then next/retry or back to the menu.
extends Control

const STAR := preload("res://art/star.svg")


func _ready() -> void:
	var won: bool = Flow.params.get("won", false)
	var stars := int(Flow.params.get("stars", 0))
	var level := int(Flow.params.get("level", 1)) + (1 if won else 0)
	load("res://scenes/level.gd").add_linen(self)
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("WON" if won else "LOST"), "title"))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(row)
	var star_nodes := []
	for i in 3:
		var star := TextureRect.new()
		star.texture = STAR
		star.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		star.custom_minimum_size = Vector2.ONE * 56.0 * UI.px
		star.modulate = UI.color("accent") if i < stars else Color(UI.color("text_muted"), 0.35)
		row.add_child(star)
		star_nodes.append(star)
	box.add_child(UI.label(tr("STARS") % stars, "body", true))
	box.add_child(UI.label(I18n.plural("STEPS", int(Flow.params.get("steps", 0))), "body", true))
	box.add_child(UI.button(tr("NEXT" if won else "RETRY"),
			func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("MENU"), func(): Flow.goto("menu")))
	if won:
		UI.toast(self, tr("KIT_SAVED"))
	Feel.slide_in.call_deferred(box)
	for i in stars:
		get_tree().create_timer(0.35 + 0.2 * i).timeout.connect(func():
			if is_instance_valid(star_nodes[i]):
				Feel.pop(star_nodes[i], 0.3)
				Audio.play("pop"))
