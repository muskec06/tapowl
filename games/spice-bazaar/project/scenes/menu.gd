# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title, the bazaar map (three streets of ten stall lanterns, one lit per
# won level) and a play button that continues from the saved level.
extends Control

const STREETS := 3
const STALLS := 10


func _ready() -> void:
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("TITLE"), "title"))
	box.add_child(UI.label(tr("MAP"), "large", true))
	for street in STREETS:
		var lit := 0
		for stall in STALLS:
			if Save.level_stars(street * STALLS + stall + 1) > 0:
				lit += 1
		var line := UI.label(tr("STREET_N") % [street + 1, lit], "body", true)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		if lit == STALLS:
			line.modulate = UI.color("accent")
		box.add_child(line)
	var level := int(Save.data.progress.last_level)
	box.add_child(UI.label(tr("LEVEL_N") % level, "body", true))
	box.add_child(UI.button(tr("PLAY"), func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("KIT_SETTINGS"), func(): Flow.goto("settings")))
