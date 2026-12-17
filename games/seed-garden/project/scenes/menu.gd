# SPDX-License-Identifier: AGPL-3.0-or-later
# Menu screen: title, the gardener's garden row being planted (one plot per level, a won
# level shows the plant its goal asked for), the count of rows in bloom, and a play button
# that continues from the saved level. The garden only shows saved progress (D-002).
extends Control

const Garden := preload("res://rules/garden.gd")
const Level := preload("res://scenes/level.gd")
const CELL := preload("res://art/cell.svg")
const COLUMNS := 5
const PLOT := 52.0  # css px

var plots: Array = []  # one Control per plot of the shown row


func _ready() -> void:
	load("res://scenes/level.gd").add_grass(self)
	var box := UI.screen_root(self)
	box.add_child(UI.label(tr("TITLE"), "title"))
	var level := int(Save.data.progress.last_level)
	var row := Garden.row_of(level)
	var planted := planted_plots(row)
	var grid := GridContainer.new()
	grid.columns = COLUMNS
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	grid.add_theme_constant_override("h_separation", int(4 * UI.px))
	grid.add_theme_constant_override("v_separation", int(4 * UI.px))
	box.add_child(grid)
	var colors := Level.load_colors()
	var size := PLOT * UI.px
	for i in Garden.ROW:
		var plot := Control.new()
		plot.custom_minimum_size = Vector2.ONE * size
		plot.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var soil := TextureRect.new()
		soil.texture = CELL
		soil.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		soil.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		soil.mouse_filter = Control.MOUSE_FILTER_IGNORE
		plot.add_child(soil)
		if planted[i]:
			var inset := size * 0.1
			var plant := Level.make_tile(Garden.goal_stage(row * Garden.ROW + i + 1),
					size - 2.0 * inset, "body", colors)
			plant.position = Vector2.ONE * inset
			plot.add_child(plant)
		grid.add_child(plot)
		plots.append(plot)
	box.add_child(UI.label(tr("GARDEN_ROW") % [row + 1, planted.count(true)], "body", true))
	box.add_child(UI.label(tr("BLOOM") % rows_in_bloom(), "body", true))
	box.add_child(UI.label(tr("LEVEL_N") % level, "body", true))
	box.add_child(UI.button(tr("PLAY"), func(): Flow.goto("level", {"level": level})))
	box.add_child(UI.button(tr("KIT_SETTINGS"), func(): Flow.goto("settings")))


## Which plots of a garden row are planted: a level counts once it was won (stars > 0).
static func planted_plots(row: int) -> Array:
	var out := []
	for i in Garden.ROW:
		out.append(Save.level_stars(row * Garden.ROW + i + 1) > 0)
	return out


## Garden rows whose ten levels are all won.
static func rows_in_bloom() -> int:
	var last := 0
	for key in Save.data.progress.levels:
		last = maxi(last, int(key))
	var count := 0
	for row in range((last + Garden.ROW - 1) / Garden.ROW):
		if not planted_plots(row).has(false):
			count += 1
	return count
