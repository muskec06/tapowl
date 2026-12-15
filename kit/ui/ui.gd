# SPDX-License-Identifier: AGPL-3.0-or-later
# UI (autoload): theme from the game palette, size scale for phones, widget helpers.
# Sizes are in viewport units; one CSS px on a REFERENCE_WIDTH phone = `px` units.
extends Node

const REFERENCE_WIDTH := 390.0
const MIN_TOUCH_DP := 48
# Font sizes in CSS px at the reference width; body is the readability minimum.
const FONT_PX := {"small": 14, "body": 16, "large": 20, "title": 28}
const PALETTE_KEYS := ["background", "surface", "primary", "on_primary", "text",
		"text_muted", "accent", "danger"]
const KIT_PALETTE := "res://addons/tapowl_kit/ui/palette.json"
const GAME_PALETTE := "res://ui/palette.json"
# Bundled OFL-1.1 font (kit/ui/fonts/fonts.json, built by tools/font.py; D-045).
const KIT_FONT := "res://addons/tapowl_kit/ui/fonts/nunito.ttf"
const SafeArea := preload("res://addons/tapowl_kit/ui/safe_area.gd")
const TapButton := preload("res://addons/tapowl_kit/ui/tap_button.gd")

var px := 1.0
var min_touch := 48
var space := 16
var palette := {}
var theme: Theme
var font: Font


func _ready() -> void:
	var width: float = ProjectSettings.get_setting("display/window/size/viewport_width", 720)
	px = width / REFERENCE_WIDTH
	min_touch = ceili(MIN_TOUCH_DP * px)
	space = roundi(12 * px)
	palette = load_palette()
	font = load_font()
	if font:
		ThemeDB.fallback_font = font
	theme = build_theme()
	get_tree().root.theme = theme
	RenderingServer.set_default_clear_color(color("background"))


func font_size(role: String) -> int:
	return roundi(FONT_PX[role] * px)


func color(name: String) -> Color:
	return palette.get(name, Color.MAGENTA)


## Kit palette overlaid with res://ui/palette.json when the game has one.
func load_palette() -> Dictionary:
	var result := {}
	for path in [KIT_PALETTE, GAME_PALETTE]:
		if not FileAccess.file_exists(path):
			continue
		var json := JSON.new()
		if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
			push_warning("ui: bad palette %s" % path)
			continue
		for key in json.data:
			if PALETTE_KEYS.has(key) and Color.html_is_valid(str(json.data[key])):
				result[key] = Color.html(json.data[key])
	return result


func load_font() -> Font:
	# Source runs (headless tools, editor) read the TTF itself, so no import step is needed;
	# an exported pack holds only the imported font, which load() returns.
	if FileAccess.file_exists(KIT_FONT):
		var file := FontFile.new()
		if file.load_dynamic_font(KIT_FONT) == OK:
			return file
	if ResourceLoader.exists(KIT_FONT):
		return load(KIT_FONT) as Font
	push_warning("UI: kit font missing, using the engine default")
	return null


func build_theme() -> Theme:
	var t := Theme.new()
	if font:
		t.default_font = font
	t.default_font_size = font_size("body")
	t.set_color("font_color", "Label", color("text"))
	t.set_font_size("font_size", "Label", font_size("body"))
	var radius := roundi(10 * px)
	var states := {
		"normal": color("primary"),
		"hover": color("primary").lightened(0.08),
		"pressed": color("primary").darkened(0.15),
		"disabled": color("surface"),
		"focus": color("primary"),
	}
	for state in states:
		var box := _box(states[state], radius, roundi(16 * px), roundi(10 * px))
		if state == "focus":
			box.draw_center = false
			box.set_border_width_all(roundi(2 * px))
			box.border_color = color("accent")
		t.set_stylebox(state, "Button", box)
	for key in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		t.set_color(key, "Button", color("on_primary"))
	t.set_color("font_disabled_color", "Button", color("text_muted"))
	t.set_font_size("font_size", "Button", font_size("large"))
	t.set_stylebox("panel", "PanelContainer", _box(color("surface"), radius, space * 2, space * 2))
	t.set_constant("separation", "VBoxContainer", space)
	t.set_constant("separation", "HBoxContainer", space)
	return t


func _box(fill: Color, radius: int, pad_x: int, pad_y: int) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.set_corner_radius_all(radius)
	box.content_margin_left = pad_x
	box.content_margin_right = pad_x
	box.content_margin_top = pad_y
	box.content_margin_bottom = pad_y
	return box


# --- widgets -------------------------------------------------------------------

func label(text: String, role := "body", muted := false) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_size_override("font_size", font_size(role))
	if muted:
		l.add_theme_color_override("font_color", color("text_muted"))
	return l


## Touch-sized button with press feedback; `on_press` may be null.
func button(text: String, on_press: Variant = null) -> Button:
	var b: Button = TapButton.new()
	b.text = text
	b.custom_minimum_size = Vector2(min_touch * 3, min_touch)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	if on_press is Callable:
		b.pressed.connect(on_press)
	return b


## Full-screen safe-area root for a screen; returns the inner VBox to fill.
func screen_root(parent: Control) -> VBoxContainer:
	var safe: MarginContainer = SafeArea.new()
	parent.add_child(safe)
	var box := VBoxContainer.new()
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	safe.add_child(box)
	return box


## Modal popup with a dim backdrop. buttons: Array of [text, Callable or null].
## Any button closes the popup after its callable runs.
func popup(parent: Node, title: String, body: String, buttons: Array) -> Control:
	var modal := Control.new()
	modal.name = "Popup"
	modal.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	modal.mouse_filter = Control.MOUSE_FILTER_STOP
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	modal.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	modal.add_child(center)
	var panel := PanelContainer.new()
	panel.custom_minimum_size.x = min_touch * 5
	center.add_child(panel)
	var box := VBoxContainer.new()
	panel.add_child(box)
	box.add_child(label(title, "title"))
	if body != "":
		box.add_child(label(body))
	for spec in buttons:
		var b := button(spec[0])
		var action: Variant = spec[1] if spec.size() > 1 else null
		b.pressed.connect(func():
			if action is Callable:
				action.call()
			modal.queue_free())
		box.add_child(b)
	parent.add_child(modal)
	return modal


## Short message near the bottom that fades out.
func toast(parent: Node, text: String, seconds := 2.0) -> Control:
	var panel := PanelContainer.new()
	panel.name = "Toast"
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var line := label(text)
	line.autowrap_mode = TextServer.AUTOWRAP_OFF  # short single line; wrapping a shrink-fit panel breaks per letter
	panel.add_child(line)
	parent.add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE,
			min_touch * 2)
	var tween := panel.create_tween()
	tween.tween_interval(seconds)
	tween.tween_property(panel, "modulate:a", 0.0, 0.3)
	tween.tween_callback(panel.queue_free)
	return panel
