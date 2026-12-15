# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit UI test: godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_ui.gd
extends SceneTree

const SafeArea := preload("res://addons/tapowl_kit/ui/safe_area.gd")

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("UI"):
		await process_frame
	var ui: Node = root.get_node("UI")
	var width: float = ProjectSettings.get_setting("display/window/size/viewport_width")
	check(is_equal_approx(ui.px, width / 390.0), "px scale")
	check(ui.font_size("body") >= roundi(16 * ui.px), "body font below 16 css px")
	check(ui.font_size("small") < ui.font_size("body"), "font scale order")
	check(ui.min_touch >= 48 * ui.px, "touch size below 48 dp")
	check(root.theme == ui.theme, "theme applied to root")
	check(ui.theme.get_font_size("font_size", "Label") == ui.font_size("body"), "label font size")
	check(ui.font != null and ui.theme.default_font == ui.font, "kit font is the theme default")
	check(ThemeDB.fallback_font == ui.font, "kit font is the fallback font")
	if ui.font:
		check(ui.font.has_char(0x011F) and ui.font.has_char(0x0131), "font has Turkish glyphs")
		check(ui.font.get_font_name().begins_with("Nunito"), "font family %s" % ui.font.get_font_name())
	check(ui.color("primary") is Color and ui.color("nope") == Color.MAGENTA, "palette lookup")
	if FileAccess.file_exists(ui.GAME_PALETTE):
		var game: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ui.GAME_PALETTE))
		check(ui.color("background") == Color.html(game.background), "game palette overrides kit")

	var host := Control.new()
	host.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_child(host)
	var pressed := []
	var b: Button = ui.button("Go", func(): pressed.append(1))
	host.add_child(b)
	check(b.custom_minimum_size.y >= ui.min_touch, "button height")
	b.pressed.emit()
	check(pressed == [1], "button callback")

	var picked := []
	var modal: Control = ui.popup(host, "Title", "Body", [["A", func(): picked.append("a")], ["B", null]])
	var buttons := modal.find_children("*", "Button", true, false)
	check(buttons.size() == 2, "popup buttons")
	buttons[0].pressed.emit()
	await process_frame
	check(picked == ["a"] and not is_instance_valid(modal), "popup runs action and closes")

	var toast: Control = ui.toast(host, "Hi", 0.05)
	check(toast.get_parent() == host, "toast shown")
	await create_timer(0.8).timeout
	check(not is_instance_valid(toast), "toast removed after fade")

	check(SafeArea.margins_for(Rect2i(0, 40, 400, 760), Vector2i(400, 800), Vector2(800, 1600))
			== [0, 80, 0, 0], "safe area margins scale")
	check(SafeArea.margins_for(Rect2i(), Vector2i(400, 800), Vector2(720, 1280)) == [0, 0, 0, 0],
			"empty safe area")
	var safe: MarginContainer = SafeArea.new()
	host.add_child(safe)
	check(safe.get_theme_constant("margin_top") == ui.space, "headless safe area = padding")

	host.queue_free()
	if failures.is_empty():
		print("KIT UI PASS")
	else:
		for f in failures:
			printerr("KIT UI FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
