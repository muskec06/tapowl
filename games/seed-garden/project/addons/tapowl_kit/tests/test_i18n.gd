# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit i18n test: godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_i18n.gd
extends SceneTree

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Flow") or not root.has_node("I18n"):
		await process_frame
	var i18n: Node = root.get_node("I18n")
	var flow: Node = root.get_node("Flow")
	var save: Node = root.get_node("Save")
	flow.fade_time = 0.0
	check(i18n.locales() == ["en", "tr"], "locales en, tr: %s" % [i18n.locales()])
	check(i18n.locales().has(i18n.locale()), "initial locale supported")

	i18n.set_locale("en")
	check(TranslationServer.translate("KIT_BACK") == "Back", "kit strings loaded (en)")
	i18n.set_locale("tr")
	check(TranslationServer.translate("KIT_BACK") == "Geri", "switch to tr")
	check(save.setting("locale") == "tr", "locale saved")
	check(i18n.initial_locale() == "tr", "saved locale wins at start")
	i18n.set_locale("xx")
	check(i18n.locale() == "tr", "unsupported locale ignored")
	check(i18n.next_locale() == "en", "next locale cycles")

	check(i18n.number(1234567) == "1.234.567" and i18n.number(-950) == "-950", "tr numbers")
	i18n.set_locale("en")
	check(i18n.number(1234567) == "1,234,567", "en numbers")
	var t := Translation.new()
	t.locale = "en"
	t.add_message("APPLES_ONE", "{n} apple")
	t.add_message("APPLES_OTHER", "{n} apples")
	TranslationServer.add_translation(t)
	check(i18n.plural("APPLES", 1) == "1 apple" and i18n.plural("APPLES", 1200) == "1,200 apples",
			"plural forms")

	check(flow.has_screen("settings"), "kit settings screen available")
	await flow.goto("settings")
	check(current_scene.name == "Settings", "settings screen shown")
	var reloaded := [false]
	flow.screen_changed.connect(func(_s): reloaded[0] = true)
	i18n.set_locale("tr")
	for i in 4:
		await process_frame
	check(reloaded[0] and flow.current == "settings", "locale change reloads the screen")
	var texts := current_scene.find_children("*", "Button", true, false).map(func(b): return b.text)
	check(texts.has("Geri"), "reloaded screen is in tr: %s" % [texts])
	i18n.set_locale("en")

	if failures.is_empty():
		print("KIT I18N PASS")
	else:
		for f in failures:
			printerr("KIT I18N FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
