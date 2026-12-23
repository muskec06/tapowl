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
	check(flow.back_action() == "menu", "back button in level: %s" % flow.back_action())
	check(not quit_on_go_back, "back button does not quit by itself")
	flow.pause(true)
	check(flow.back_action() == "resume", "back button while paused")
	check(paused and flow.is_paused(), "pause on")
	flow.pause(false)
	check(not paused, "pause off")
	check(await flow.back(), "back works")
	check(flow.current == "menu" and current_scene.name == "Menu", "back to menu")
	check(flow.history == ["menu"], "history after back: %s" % [flow.history])
	check(flow.back_action() == "quit", "back button in menu quits")
	if flow.has_screen("settings"):
		var consent: Node = root.get_node("Consent")
		consent.privacy_options = true
		root.get_node("Save").data.purchases = {"owned": {}, "payer": false}
		check(await flow.goto("settings"), "goto settings")
		check(flow.back_action() == "back", "back button in settings goes back")
		check(current_scene.find_child("PrivacyOptions", true, false) != null,
				"privacy options entry when UMP requires it")
		if root.get_node("Iap").products.has("remove_ads"):
			check(current_scene.find_child("RemoveAds", true, false) != null
					and current_scene.find_child("RestorePurchases", true, false) != null,
					"remove ads and restore purchases in settings")
		consent.privacy_options = false
		check(current_scene.find_child("Licenses", true, false) != null, "licenses entry in settings")
		check(await flow.goto("licenses"), "goto licenses")
		var texts := []
		for l in current_scene.find_children("*", "Label", true, false):
			texts.append(l.text)
		var all := "\n".join(texts)
		check("Nunito Project Authors" in all and "Juan Linietsky" in all and "FreeType" in all
				and not "Poing" in all, "licenses: font, engine and only the plugins present")
		check(flow.back_action() == "back" and await flow.back() and flow.current == "settings",
				"back to settings")
		flow.go_back()
		while flow.busy or flow.current != "menu":
			await process_frame
		check(current_scene.name == "Menu", "back button returns to menu")
	# Boot of a build with real ads: the age question comes first, once.
	var gate: Node = root.get_node("Consent")
	gate.provider.asks_age = true
	root.get_node("Save").data.erase("age_group")
	gate.reset()
	flow.current = ""
	change_scene_to_file("res://addons/tapowl_kit/flow/boot.tscn")
	while flow.busy or flow.current != "age":
		await process_frame
	check(not gate.gathered and flow.back_action() == "quit", "age question before consent and menu")
	current_scene.find_child("Adult", true, false).pressed.emit()
	while flow.busy or flow.current != "menu":
		await process_frame
	check(gate.age() == "adult" and gate.gathered and flow.history == ["menu"],
			"the answer starts consent and opens the menu")
	flow.current = ""
	change_scene_to_file("res://addons/tapowl_kit/flow/boot.tscn")
	while flow.busy or flow.current == "":
		await process_frame
	check(flow.current == "menu", "the age is asked only once")
	gate.provider.asks_age = false
	root.get_node("Save").data.erase("age_group")
	root.get_node("Save").save_data()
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
