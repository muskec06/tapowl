# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit flow test, run inside a game whose template has menu, level and result screens:
# godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_flow.gd
extends SceneTree

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Flow"):
		await process_frame
	var flow: Node = root.get_node("Flow")
	flow.fade_time = 0.05
	check(await flow.goto("menu"), "goto menu")
	check(flow.current == "menu" and current_scene.name == "Menu", "menu shown")
	check(await flow.goto("level", {"level": 2}), "goto level")
	check(current_scene.name == "Level" and flow.params.level == 2, "level shown with params")
	check(not flow.has_screen("nope"), "missing screen reported")
	flow.pause(true)
	check(paused and flow.is_paused(), "pause on")
	flow.pause(false)
	check(not paused, "pause off")
	check(await flow.back(), "back works")
	check(flow.current == "menu" and current_scene.name == "Menu", "back to menu")
	check(flow.history == ["menu"], "history after back: %s" % [flow.history])
	flow.dry_run = true
	check(not await flow.goto("level", {"level": 4}) and not await flow.back(), "dry run moves")
	check(flow.current == "menu" and flow.requests == [{"screen": "level", "params": {"level": 4}},
			{"screen": "<back>", "params": {}}], "dry run records: %s" % [flow.requests])
	flow.dry_run = false
	if failures.is_empty():
		print("KIT FLOW PASS")
	else:
		for f in failures:
			printerr("KIT FLOW FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
