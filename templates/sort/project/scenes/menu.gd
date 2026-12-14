# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title and a play button that continues from the saved level.
extends Control


func _ready() -> void:
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("TITLE"), "title"))
	var level := int(Save.data.progress.last_level)
	box.add_child(UI.label(tr("LEVEL_N") % level, "body", true))
	box.add_child(UI.button(tr("PLAY"), func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("KIT_SETTINGS"), func(): Flow.goto("settings")))
