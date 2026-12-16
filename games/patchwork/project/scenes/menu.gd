# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title, the quilt being sewn (one square per won level, ten to a quilt),
# the shelf count of finished quilts, and a play button that continues from the saved
# level. The quilt only shows saved progress (D-002).
extends Control

const CELL := preload("res://art/cell.svg")
const BLOCK := preload("res://art/block.svg")
const SHAPES := [preload("res://art/shape_0.svg"), preload("res://art/shape_1.svg"),
		preload("res://art/shape_2.svg"), preload("res://art/shape_3.svg"),
		preload("res://art/shape_4.svg"), preload("res://art/shape_5.svg"),
		preload("res://art/shape_6.svg"), preload("res://art/shape_7.svg")]
const ITEMS_JSON := "res://ui/items.json"
const QUILT := 10  # squares per quilt
const COLUMNS := 5
const SQUARE := 52.0  # css px

var quilt_squares: Array = []  # one Control per square of the shown quilt


func _ready() -> void:
	load("res://scenes/level.gd").add_linen(self)
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("TITLE"), "title"))
	var level := int(Save.data.progress.last_level)
	var number := current_quilt(level)
	var sewn := sewn_squares(number)
	var quilt := GridContainer.new()
	quilt.columns = COLUMNS
	quilt.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	quilt.add_theme_constant_override("h_separation", int(4 * UI.px))
	quilt.add_theme_constant_override("v_separation", int(4 * UI.px))
	box.add_child(quilt)
	var colors := _colors()
	for i in QUILT:
		var square := Control.new()
		square.custom_minimum_size = Vector2.ONE * SQUARE * UI.px
		square.mouse_filter = Control.MOUSE_FILTER_IGNORE
		square.add_child(_layer(CELL, Color.WHITE))
		if sewn[i]:
			square.add_child(_layer(BLOCK, colors[i % colors.size()]))
			square.add_child(_layer(SHAPES[i % SHAPES.size()], Color.WHITE))
		quilt.add_child(square)
		quilt_squares.append(square)
	box.add_child(UI.label(tr("QUILT_N") % [number + 1, sewn.count(true)], "body", true))
	box.add_child(UI.label(tr("SHELF") % finished_quilts(), "body", true))
	box.add_child(UI.label(tr("LEVEL_N") % level, "body", true))
	box.add_child(UI.button(tr("PLAY"), func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("KIT_SETTINGS"), func(): Flow.goto("settings")))


## The quilt the next level belongs to (0-based).
static func current_quilt(next_level: int) -> int:
	return (maxi(next_level, 1) - 1) / QUILT


## Which squares of a quilt are sewn: a level counts once it was won (stars > 0).
static func sewn_squares(quilt: int) -> Array:
	var out := []
	for i in QUILT:
		out.append(Save.level_stars(quilt * QUILT + i + 1) > 0)
	return out


## Quilts whose ten levels are all won.
static func finished_quilts() -> int:
	var last := 0
	for key in Save.data.progress.levels:
		last = maxi(last, int(key))
	var count := 0
	for quilt in range((last + QUILT - 1) / QUILT):
		if not sewn_squares(quilt).has(false):
			count += 1
	return count


func _colors() -> Array:
	var out := []
	var json := JSON.new()
	if FileAccess.file_exists(ITEMS_JSON) and json.parse(FileAccess.get_file_as_string(ITEMS_JSON)) == OK:
		for c in json.data.get("colors", []):
			out.append(Color(c))
	return out if not out.is_empty() else [Color.RED, Color.GREEN, Color.BLUE]


func _layer(texture: Texture2D, tint: Color) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = texture
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.modulate = tint
	return rect
