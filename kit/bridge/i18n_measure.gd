# SPDX-License-Identifier: AGPL-3.0-or-later
# Headless i18n layout check: builds each screen in every locale on a 390x844 phone
# (viewport width x matching height) and reports text that does not fit.
# Usage: godot --headless --path project --script res://addons/tapowl_kit/bridge/i18n_measure.gd \
#        -- --screens menu,level,result,settings,age
# Prints `OVERFLOW <locale> <screen> <node> <reason>` lines and one
# `I18N MEASURE {"checked":..,"overflows":..,"locales":[..]}` line.
extends SceneTree

const PHONE := Vector2(390, 844)
const PARAMS := {"level": 1, "won": true, "steps": 3}


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Flow") or not root.has_node("UI"):
		await process_frame
	var flow: Node = root.get_node("Flow")
	var ui: Node = root.get_node("UI")
	var i18n: Node = root.get_node("I18n")
	var screens := ["menu", "level", "result", "settings", "age"]
	var args := OS.get_cmdline_user_args()
	var at := args.find("--screens")
	if at >= 0 and at + 1 < args.size():
		screens = Array(args[at + 1].split(","))
	var width: float = ProjectSettings.get_setting("display/window/size/viewport_width")
	var size := Vector2(width, roundf(width * PHONE.y / PHONE.x))
	var checked := 0
	var overflows := 0
	for loc in i18n.locales():
		TranslationServer.set_locale(loc)
		for screen in screens:
			if not flow.has_screen(screen):
				continue
			flow.params = PARAMS.duplicate()
			var viewport := SubViewport.new()
			viewport.size = Vector2i(size)
			viewport.disable_3d = true
			root.add_child(viewport)
			var holder := Control.new()
			holder.theme = ui.theme
			holder.size = size
			viewport.add_child(holder)
			var node: Control = load(flow.screen_path(screen)).instantiate()
			holder.add_child(node)
			for i in 4:
				await process_frame
			for control in node.find_children("*", "Control", true, false):
				var reason := _problem(control, size)
				if control is Label or control is Button:
					checked += 1
				if reason != "":
					overflows += 1
					print("OVERFLOW %s %s %s %s" % [loc, screen, node.get_path_to(control), reason])
			viewport.queue_free()
			await process_frame
	print("I18N MEASURE " + JSON.stringify({"checked": checked, "overflows": overflows,
			"locales": i18n.locales()}))
	quit(0)


func _problem(c: Control, screen: Vector2) -> String:
	if not c.is_visible_in_tree() or not (c is Label or c is Button):
		return ""
	var text: String = c.text
	if text.strip_edges() == "":
		return ""
	var rect := c.get_global_rect()
	if rect.position.x < -1 or rect.end.x > screen.x + 1:
		return "off screen (%d..%d of %d): %s" % [rect.position.x, rect.end.x, screen.x, text]
	if c is Label and c.autowrap_mode != TextServer.AUTOWRAP_OFF:
		var font: Font = c.get_theme_font("font")
		var font_size: int = c.get_theme_font_size("font_size")
		for word in text.split(" ", false):
			var w := font.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
			if w > c.size.x + 1:
				return "word wider than label (%d > %d): %s" % [w, c.size.x, word]
	return ""
