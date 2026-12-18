# SPDX-License-Identifier: AGPL-3.0-or-later
# Onboarding bot for the onboarding gate: opens level 1 and only presses the control the
# screen's on-screen hint points at (`onboarding_target() -> Control`, null when no hint
# is shown), until the screen asks Flow for the result. Prints
# `ONBOARDING {"finished":bool,"won":bool,"presses":n,"reason":".."}`.
# Usage: godot --headless --path project --script res://addons/tapowl_kit/bridge/onboarding.gd
extends SceneTree

const PHONE := Vector2(390, 844)
const MAX_PRESSES := 200
const SETTLE_FRAMES := 240  # frames to wait for the screen to move on after the last press


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Flow") or not root.has_node("UI"):
		await process_frame
	var flow: Node = root.get_node("Flow")
	var ui: Node = root.get_node("UI")
	root.get_node("Save").data.settings.reduce_motion = true
	flow.dry_run = true
	flow.params = {"level": 1}
	var width: float = ProjectSettings.get_setting("display/window/size/viewport_width")
	var size := Vector2(width, roundf(width * PHONE.y / PHONE.x))
	var viewport := SubViewport.new()
	viewport.size = Vector2i(size)
	viewport.disable_3d = true
	root.add_child(viewport)
	var holder := Control.new()
	holder.theme = ui.theme
	holder.size = size
	viewport.add_child(holder)
	var level: Control = load(flow.screen_path("level")).instantiate()
	holder.add_child(level)
	for i in 4:
		await process_frame
	var report := {"finished": false, "won": false, "presses": 0, "reason": ""}
	if not level.has_method("onboarding_target"):
		report.reason = "level screen has no onboarding_target()"
	else:
		while report.presses < MAX_PRESSES and flow.requests.is_empty():
			var target: Variant = level.onboarding_target()
			if target == null:
				for i in SETTLE_FRAMES:
					if not flow.requests.is_empty():
						break
					await process_frame
				if flow.requests.is_empty():
					report.reason = "no hint shown and the level did not end"
				break
			_press(target)
			report.presses += 1
			for i in 3:
				await process_frame
		for r in flow.requests:
			if r.screen == "result":
				report.finished = true
				report.won = bool(r.params.get("won", false))
		if not report.finished and report.reason == "":
			report.reason = "level 1 not finished after %d presses" % report.presses
	print("ONBOARDING " + JSON.stringify(report))
	quit(0)


func _press(target: Control) -> void:
	if target is BaseButton:
		target.pressed.emit()
		return
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = target.size / 2.0
	target.gui_input.emit(click)
