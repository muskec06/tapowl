# SPDX-License-Identifier: AGPL-3.0-or-later
# Headless UI dump for the input and readability gates: builds each screen per locale on
# a 390x844 phone and prints one `UI {json}` line per screen with every visible Control
# (rect in CSS px, text, font size, colors, interactive) and the safe area. Then, with
# Flow.dry_run, presses each enabled button of a fresh copy of the screen and prints
# `LINKS {"screen":..,"targets":[..]}` with the navigation each press asked for.
# Usage: godot --headless --path project --script res://addons/tapowl_kit/bridge/ui_dump.gd \
#        -- [--screens menu,level,result,settings,age]
extends SceneTree

const PHONE := Vector2(390, 844)
const PARAMS := {"level": 1, "won": true, "steps": 3, "stars": 3}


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
	var css := PHONE.x / width
	flow.dry_run = true
	# Measure final layouts: motion presets are skipped (not saved to disk).
	root.get_node("Save").data.settings.reduce_motion = true
	for loc in i18n.locales():
		TranslationServer.set_locale(loc)
		for screen in screens:
			if not flow.has_screen(screen):
				continue
			var built: Array = await _build(flow, ui, screen, size)
			var node: Control = built[1]
			var controls := []
			for c in node.find_children("*", "Control", true, false):
				if c.is_visible_in_tree():
					controls.append(_describe(node, c, css, ui))
			var safe := Rect2(Vector2.ZERO, PHONE)
			var area := node.find_children("*", "MarginContainer", true, false)
			if not area.is_empty() and area[0].get_script() != null:
				var m: MarginContainer = area[0]
				var pad: float = ui.space
				safe = Rect2(Vector2(m.get_theme_constant("margin_left") - pad,
						m.get_theme_constant("margin_top") - pad) * css,
						PHONE - Vector2(m.get_theme_constant("margin_left")
						+ m.get_theme_constant("margin_right") - 2 * pad,
						m.get_theme_constant("margin_top")
						+ m.get_theme_constant("margin_bottom") - 2 * pad) * css)
			print("UI " + JSON.stringify({"screen": screen, "locale": loc,
					"size": [PHONE.x, PHONE.y], "safe": _rect(safe),
					"background": ui.color("background").to_html(false),
					"controls": controls}))
			built[0].queue_free()
			await process_frame
	TranslationServer.set_locale(i18n.locales()[0])
	for screen in screens:
		if flow.has_screen(screen):
			print("LINKS " + JSON.stringify({"screen": screen,
					"targets": await _links(flow, ui, screen, size)}))
	quit(0)


func _build(flow: Node, ui: Node, screen: String, size: Vector2) -> Array:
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
	return [viewport, node]


## Press every enabled button of a fresh screen; return the screens they asked for.
func _links(flow: Node, ui: Node, screen: String, size: Vector2) -> Array:
	var targets := []
	var count := 0
	var first: Array = await _build(flow, ui, screen, size)
	count = _buttons(first[1]).size()
	first[0].queue_free()
	for i in count:
		var built: Array = await _build(flow, ui, screen, size)
		var buttons := _buttons(built[1])
		flow.requests.clear()
		if i < buttons.size():
			buttons[i].pressed.emit()
			for f in 3:
				await process_frame
		for r in flow.requests:
			if not targets.has(r.screen):
				targets.append(r.screen)
		built[0].queue_free()
		await process_frame
	return targets


func _buttons(node: Node) -> Array:
	var out := []
	for b in node.find_children("*", "BaseButton", true, false):
		if b.is_visible_in_tree() and not b.disabled:
			out.append(b)
	return out


func _describe(screen: Control, c: Control, css: float, ui: Node) -> Dictionary:
	var d := {"path": str(screen.get_path_to(c)), "type": c.get_class(),
			"rect": _rect(Rect2(c.get_global_rect().position * css, c.get_global_rect().size * css)),
			"interactive": c is BaseButton or (c.mouse_filter == Control.MOUSE_FILTER_STOP
					and not c.gui_input.get_connections().is_empty()),
			"disabled": c is BaseButton and c.disabled}
	if c is Label or c is Button:
		d.text = c.text
		d.font_px = snappedf(c.get_theme_font_size("font_size") * css, 0.1)
		var fg: Color
		var bg := _background(c, ui)
		if c is Button:
			var state := "disabled" if c.disabled else "normal"
			fg = c.get_theme_color("font_disabled_color" if c.disabled else "font_color")
			var box := c.get_theme_stylebox(state)
			if box is StyleBoxFlat and box.draw_center:
				bg = box.bg_color.blend(Color(bg, 1.0)) if box.bg_color.a < 1.0 else box.bg_color
		else:
			fg = c.get_theme_color("font_color")
		fg = fg * _modulate(c)
		d.fg = Color(bg, 1.0).blend(fg).to_html(false)
		d.bg = bg.to_html(false)
	return d


## Opaque color behind a control: nearest panel, color rect or button, else the screen.
func _background(c: Control, ui: Node) -> Color:
	var n: Node = c.get_parent()
	while n != null and n is CanvasItem:
		if n is ColorRect and n.color.a > 0.5:
			return Color(n.color, 1.0)
		if n is PanelContainer or n is Panel:
			var box: StyleBox = n.get_theme_stylebox("panel")
			if box is StyleBoxFlat and box.draw_center and box.bg_color.a > 0.5:
				return Color(box.bg_color, 1.0)
		if n is Button:
			var b: StyleBox = n.get_theme_stylebox("normal")
			if b is StyleBoxFlat and b.draw_center:
				return Color(b.bg_color, 1.0)
		n = n.get_parent()
	return ui.color("background")


func _modulate(c: CanvasItem) -> Color:
	var m := c.self_modulate
	var n: Node = c
	while n != null and n is CanvasItem:
		m *= n.modulate
		n = n.get_parent()
	return m


func _rect(r: Rect2) -> Array:
	return [snappedf(r.position.x, 0.1), snappedf(r.position.y, 0.1),
			snappedf(r.size.x, 0.1), snappedf(r.size.y, 0.1)]
