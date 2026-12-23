# SPDX-License-Identifier: AGPL-3.0-or-later
# Age question, shown once at the first start of a build with real ads (Consent.needs_age,
# D-067). Both answers look the same; only "under 18" or "18 or older" is stored on the
# device. Then the consent flow starts and the menu opens.
extends Control


func _ready() -> void:
	var box: VBoxContainer = UI.screen_root(self)
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(UI.label(tr("KIT_AGE_TITLE"), "title"))
	box.add_child(UI.label(tr("KIT_AGE_NOTE"), "body", true))
	var under: Button = UI.button(tr("KIT_AGE_UNDER_18"), _choose.bind("under_18"))
	var adult: Button = UI.button(tr("KIT_AGE_ADULT"), _choose.bind("adult"))
	under.name = "Under18"
	adult.name = "Adult"
	box.add_child(under)
	box.add_child(adult)
	await get_tree().process_frame
	await get_tree().process_frame
	if is_inside_tree():
		# Button centers in screen pixels, read by the emulator smoke test.
		var to_px := get_viewport().get_screen_transform()
		var u := Vector2i(to_px * under.get_global_rect().get_center())
		var a := Vector2i(to_px * adult.get_global_rect().get_center())
		print("TAPOWL age under_18=%d,%d adult=%d,%d" % [u.x, u.y, a.x, a.y])


func _choose(value: String) -> void:
	if Flow.busy:
		return
	Consent.set_age(value)
	Consent.gather()
	Flow.history.clear()
	Flow.goto("menu")
