# SPDX-License-Identifier: AGPL-3.0-or-later
# Result screen: won or lost, then next/retry or back to the menu.
extends Control


func _ready() -> void:
	var won: bool = Flow.params.get("won", false)
	var level := int(Flow.params.get("level", 1)) + (1 if won else 0)
	var box := UI.screen_root(self)
	var title := UI.label(tr("WON" if won else "LOST"), "title")
	box.add_child(title)
	box.add_child(UI.label(I18n.plural("STEPS", int(Flow.params.get("steps", 0))), "body", true))
	box.add_child(UI.button(tr("NEXT" if won else "RETRY"),
			func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("MENU"), func(): Flow.goto("menu")))
	if won:
		UI.toast(self, tr("KIT_SAVED"))
		Feel.particles("confetti", self, Vector2(get_viewport_rect().size.x / 2,
				get_viewport_rect().size.y))
	Feel.slide_in.call_deferred(box)
