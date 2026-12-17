# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen: renders the board, the goal tiles, the next-tile queue and the moves left
# from the rules state and forwards taps (tap a tile, then an equal tile next to it to
# merge them into it). Undo, restart and hint go through the rules; hint and extra undos
# are rewarded videos offered by the kit (D-002, D-026).
extends Control

const Rules := preload("res://rules/rules.gd")
const Generator := preload("res://rules/generator.gd")
const CELL := preload("res://art/cell.svg")
const POINTER := preload("res://art/pointer.svg")
const SHAPES := [preload("res://art/shape_0.svg"), preload("res://art/shape_1.svg"),
		preload("res://art/shape_2.svg"), preload("res://art/shape_3.svg"),
		preload("res://art/shape_4.svg"), preload("res://art/shape_5.svg"),
		preload("res://art/shape_6.svg"), preload("res://art/shape_7.svg"),
		preload("res://art/shape_8.svg")]  # stages 1..9: seed .. great tree
const GRASS := preload("res://art/grass.svg")
const FRAME := preload("res://art/frame.svg")
const STONE := preload("res://art/stone.svg")
const FRAME_EDGE := 20  # texture px of frame.svg kept unstretched at each side
const ITEMS_JSON := "res://ui/items.json"
const UNDO_FREE := 3
const MAX_CELL := 72.0  # css px
const SMALL_TILE := 44.0  # css px, goal and queue tiles
const QUEUE_SHOWN := 3

var rules := Rules.new()
var level := 1
var state: Dictionary
var selected := -1
var undo_left := UNDO_FREE
var colors: Array = []
var board: Control
var cell_nodes: Array = []
var goal_nodes: Array = []  # [{root, label}] per goal entry
var queue_box: HBoxContainer
var queue_label: Label
var moves_label: Label
var undo_button: Button
var busy := false
var cell_size := 56.0
var pointer: TextureRect
var pointer_tween: Tween
var pointer_base := Vector2.INF
var breath: Tween
var queue_breath: Tween


func _ready() -> void:
	level = int(Flow.params.get("level", 1))
	state = rules.new_game(level, level)
	_load_colors()
	Analytics.level_start(level)
	add_grass(self)
	var box := UI.screen_root(self)
	var top := HBoxContainer.new()
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(top)
	var menu := UI.button(tr("MENU"), func(): Flow.goto("menu"))
	menu.custom_minimum_size.x = UI.min_touch
	top.add_child(menu)
	var title := UI.label(tr("LEVEL_N") % level, "large", true)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	var help := UI.button("?", func():
		UI.popup(self, tr("HELP"), tr("HOW"), [[tr("KIT_OK"), null]]))
	help.custom_minimum_size.x = UI.min_touch
	top.add_child(help)
	var goal := UI.label(tr(intro_key(level)), "body", true)
	goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(goal)
	var goals := HBoxContainer.new()
	goals.alignment = BoxContainer.ALIGNMENT_CENTER
	goals.add_theme_constant_override("separation", int(16 * UI.px))
	box.add_child(goals)
	for g in state.goal:
		var chip := HBoxContainer.new()
		chip.add_theme_constant_override("separation", int(6 * UI.px))
		chip.add_child(_tile(g[0], SMALL_TILE * UI.px, "body"))
		var count := UI.label("", "body")
		count.autowrap_mode = TextServer.AUTOWRAP_OFF
		chip.add_child(count)
		goals.add_child(chip)
		goal_nodes.append({"root": chip, "label": count})
	var info := HBoxContainer.new()
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	info.add_theme_constant_override("separation", int(10 * UI.px))
	box.add_child(info)
	moves_label = UI.label("", "body")
	moves_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	info.add_child(moves_label)
	queue_label = UI.label("", "body", true)
	queue_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	info.add_child(queue_label)
	queue_box = HBoxContainer.new()
	queue_box.add_theme_constant_override("separation", int(4 * UI.px))
	info.add_child(queue_box)
	var center := CenterContainer.new()
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(center)
	board = Control.new()
	center.add_child(board)
	var bar := HBoxContainer.new()
	bar.alignment = BoxContainer.ALIGNMENT_CENTER
	bar.add_theme_constant_override("separation", int(8 * UI.px))
	box.add_child(bar)
	undo_button = UI.button("", _on_undo)
	var buttons := [undo_button, UI.button(tr("RESTART"), _on_restart), UI.button(tr("HINT"), _on_hint)]
	for b in buttons:
		b.custom_minimum_size.x = UI.min_touch
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.add_child(b)
	_build_board()
	pointer = TextureRect.new()
	pointer.texture = POINTER
	pointer.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pointer.size = Vector2.ONE * 36.0 * UI.px
	pointer.top_level = true
	pointer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pointer.modulate = UI.color("accent")
	pointer.visible = false
	add_child(pointer)
	_refresh()


func _load_colors() -> void:
	colors = load_colors()


## The line under the title: the tutorial on level 1, a note on the first level with the
## seed bag, with stones and with no spare water, else the goal.
static func intro_key(at: int) -> String:
	if at == 1:
		return "TUTORIAL"
	var now := Generator.params(at)
	var before := Generator.params(at - 1)
	if now.queue > 0 and before.queue == 0:
		return "BAG_INTRO"
	if now.blocked > 0 and before.blocked == 0:
		return "STONES_INTRO"
	if now.slack == 0 and before.slack > 0:
		return "TIGHT_INTRO"
	return "GOAL"


## The lawn under a screen: tiled grass behind everything else.
static func add_grass(screen: Control) -> void:
	var grass := TextureRect.new()
	grass.texture = GRASS
	grass.stretch_mode = TextureRect.STRETCH_TILE
	grass.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	grass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	grass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(grass)


## The item colors from ui/items.json (a fallback set when missing).
static func load_colors() -> Array:
	var out := []
	var json := JSON.new()
	if FileAccess.file_exists(ITEMS_JSON) and json.parse(FileAccess.get_file_as_string(ITEMS_JSON)) == OK:
		for c in json.data.get("colors", []):
			out.append(Color(c))
	return out if not out.is_empty() else [Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW]


func tile_color(value: int) -> Color:
	return colors[(value - 1) % colors.size()]


func _tile(value: int, size: float, role: String) -> Panel:
	return make_tile(value, size, role, colors)


func _paint(panel: Panel, value: int) -> void:
	paint(panel, value, colors)


## A plant of one stage: a colored panel with the stage's symbol and its number, so the
## stage never rests on color alone. Shared with the menu's garden.
static func make_tile(value: int, size: float, role: String, palette: Array) -> Panel:
	var panel := Panel.new()
	panel.custom_minimum_size = Vector2.ONE * size
	panel.size = Vector2.ONE * size
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var symbol := TextureRect.new()
	symbol.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	symbol.mouse_filter = Control.MOUSE_FILTER_IGNORE
	symbol.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel.add_child(symbol)
	var number := UI.label("", "body" if role == "large" else "small")
	number.autowrap_mode = TextServer.AUTOWRAP_OFF
	number.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	number.anchor_right = 0.42  # badge in the top-left corner, clear of the plant
	number.anchor_bottom = 0.42
	number.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	number.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	number.add_theme_color_override("font_color", UI.color("on_primary"))
	number.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(number)
	paint(panel, value, palette)
	return panel


static func paint(panel: Panel, value: int, palette: Array) -> void:
	panel.visible = value >= 1
	if value < 1:
		return
	var style := StyleBoxFlat.new()
	style.bg_color = palette[(value - 1) % palette.size()]
	style.set_corner_radius_all(int(panel.custom_minimum_size.x * 0.18))
	panel.add_theme_stylebox_override("panel", style)
	var symbol: TextureRect = panel.get_child(0)
	symbol.texture = SHAPES[(value - 1) % SHAPES.size()]
	var number: Label = panel.get_child(1)
	number.text = str(value)


func _build_board() -> void:
	var usable: float = (UI.REFERENCE_WIDTH - 32.0) / state.width
	cell_size = maxf(minf(MAX_CELL, minf(usable, 360.0 / state.height)), 48.0) * UI.px
	board.custom_minimum_size = Vector2(state.width, state.height) * cell_size
	var frame := NinePatchRect.new()
	frame.texture = FRAME
	frame.patch_margin_left = FRAME_EDGE
	frame.patch_margin_top = FRAME_EDGE
	frame.patch_margin_right = FRAME_EDGE
	frame.patch_margin_bottom = FRAME_EDGE
	var rim := 12.0 * UI.px
	frame.position = -Vector2.ONE * rim
	frame.size = board.custom_minimum_size + Vector2.ONE * 2.0 * rim
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.add_child(frame)
	for i in state.cells.size():
		if state.cells[i] == Rules.BLOCKED:  # a stone: nothing grows here
			var stone := TextureRect.new()
			stone.texture = STONE
			stone.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			stone.position = Vector2(i % state.width, i / state.width) * cell_size
			stone.size = Vector2.ONE * cell_size
			stone.mouse_filter = Control.MOUSE_FILTER_IGNORE
			board.add_child(stone)
			cell_nodes.append(null)
			continue
		var cell := Control.new()
		cell.position = Vector2(i % state.width, i / state.width) * cell_size
		cell.size = Vector2.ONE * cell_size
		cell.pivot_offset = cell.size / 2.0
		cell.mouse_filter = Control.MOUSE_FILTER_STOP
		cell.gui_input.connect(_on_cell_input.bind(i))
		var back := TextureRect.new()
		back.texture = CELL
		back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		back.mouse_filter = Control.MOUSE_FILTER_IGNORE
		cell.add_child(back)
		var inset := cell_size * 0.08
		var tile := _tile(0, cell_size - 2.0 * inset, "large")
		tile.position = Vector2.ONE * inset
		tile.pivot_offset = tile.size / 2.0
		cell.add_child(tile)
		board.add_child(cell)
		cell_nodes.append({"root": cell, "back": back, "tile": tile})


func _refresh() -> void:
	undo_button.text = tr("UNDO_N") % undo_left
	moves_label.text = tr("MOVES_LEFT") % rules.moves_left(state)
	for i in cell_nodes.size():
		var c: Variant = cell_nodes[i]
		if c == null:
			continue
		_paint(c.tile, state.cells[i])
		var back: TextureRect = c.back
		back.modulate = UI.color("accent") if i == selected else Color.WHITE
	for g in goal_nodes.size():
		var goal: Array = state.goal[g]
		var made := mini(int(state.made.get(goal[0], 0)), goal[1])
		var label: Label = goal_nodes[g].label
		label.text = "%d/%d" % [made, goal[1]]
	var coming: Array = state.queue.slice(state.next, state.next + QUEUE_SHOWN)
	queue_label.text = tr("COMING") if not coming.is_empty() else tr("COMING_NONE")
	if queue_breath != null:
		queue_breath.kill()
		queue_breath = null
	for child in queue_box.get_children():
		queue_box.remove_child(child)
		child.queue_free()
	for v in coming:
		queue_box.add_child(_tile(v, SMALL_TILE * UI.px, "body"))
	if not coming.is_empty():
		var first: Control = queue_box.get_child(0)
		first.pivot_offset = first.custom_minimum_size / 2.0
		queue_breath = Feel.breathe(first, 0.05, 1.4)
	_place_pointer.call_deferred()


## The control the on-screen hint points at: on level 1 the tile to take, then the tile
## to merge it into; else null.
func onboarding_target() -> Control:
	if level != 1 or busy or rules.is_done(state):
		return null
	var move: Variant = rules.hint(state)
	if move == null:
		return null
	return cell_nodes[move.y if selected == move.x else move.x].root


func _place_pointer() -> void:
	if pointer == null:
		return
	var target := onboarding_target()
	pointer.visible = target != null
	if target == null:
		pointer_base = Vector2.INF
		return
	var rect := target.get_global_rect()
	var at := Vector2(rect.get_center().x - pointer.size.x / 2.0,
			rect.position.y - pointer.size.y - 4.0 * UI.px)
	if at.distance_to(pointer_base) < 1.0:
		return
	pointer_base = at
	if pointer_tween != null:
		pointer_tween.kill()
	pointer.position = at
	pointer_tween = Feel.drift(pointer, Vector2(0, -8.0 * UI.px), 0.35)


## The layout settles over the first frames (and on resize): keep the pointer on target.
func _process(_delta: float) -> void:
	if level == 1:
		_place_pointer()


## True once per press: a touch, or a real mouse click (not the click Godot emulates
## from a touch).
static func is_tap(event: InputEvent) -> bool:
	if event is InputEventScreenTouch:
		return event.pressed
	return event is InputEventMouseButton and event.pressed \
			and event.button_index == MOUSE_BUTTON_LEFT \
			and event.device != InputEvent.DEVICE_ID_EMULATION


func _on_cell_input(event: InputEvent, index: int) -> void:
	if is_tap(event):
		tap_cell(index)


## Pick a tile, or merge the picked tile into this one when they are equal neighbors.
## Tapping the picked tile again lets go; tapping another tile picks that one instead.
func tap_cell(index: int) -> void:
	if busy or rules.is_done(state):
		return
	var value: int = state.cells[index]
	if selected == index:
		_select(-1)
		Audio.play("tap")
		return
	if selected >= 0:
		var action := Vector2i(selected, index)
		if rules.is_legal(state, action):
			_select(-1)
			_act(action)
			return
		Feel.shake(cell_nodes[index].root, 8.0)
		Audio.play("tap")
		Feel.haptic("medium")
		_select(index if value >= 1 else -1)
		return
	if value < 1:
		Feel.shake(cell_nodes[index].root, 6.0)
		Audio.play("tap")
		Feel.haptic("medium")
		return
	_select(index)
	Audio.play("tap")
	Feel.haptic("light")


func _select(index: int) -> void:
	selected = index
	if breath != null:
		breath.kill()
		breath = null
	for c in cell_nodes:
		if c != null:
			c.tile.scale = Vector2.ONE
	_refresh()
	if index >= 0:
		breath = Feel.breathe(cell_nodes[index].tile, 0.06, 0.8)


func _act(action: Vector2i) -> void:
	var before := _goals_met()
	state = rules.apply(state, action)
	_refresh()
	Audio.play("pop")
	Feel.haptic("light")
	Feel.pop(cell_nodes[action.y].tile, 0.25)
	Feel.squash(cell_nodes[action.x].tile)
	Feel.particles("burst", self, cell_nodes[action.y].root.get_global_rect().get_center())
	var after := _goals_met()
	for g in goal_nodes.size():
		if after[g] and not before[g]:
			var chip: Control = goal_nodes[g].root
			chip.pivot_offset = chip.size / 2.0
			Feel.pop(chip, 0.3)
			Feel.particles("burst", self, chip.get_global_rect().get_center())
			Feel.haptic("medium")
			Audio.play("success")
	if rules.is_done(state):
		_finish()


func _goals_met() -> Array:
	var out := []
	for g in state.goal:
		out.append(int(state.made.get(g[0], 0)) >= g[1])
	return out


func _on_undo() -> void:
	if busy or state.moves.is_empty():
		return
	if undo_left <= 0:
		Ads.offer_rewarded(self, "undo", func():
			undo_left += UNDO_FREE
			_refresh())
		return
	undo_left -= 1
	state = rules.undo(state)
	_select(-1)
	Audio.play("tap")


func _on_restart() -> void:
	if busy:
		return
	state = rules.new_game(level, level)
	undo_left = UNDO_FREE
	_select(-1)
	Feel.squash(board)


func _on_hint() -> void:
	if busy:
		return
	Ads.offer_rewarded(self, "hint", func():
		var move: Variant = rules.hint(state)
		if move == null:
			return
		_select(move.x)
		Feel.bounce(cell_nodes[move.y].root, 12.0))


func _finish() -> void:
	busy = true
	var result: Dictionary = rules.result(state)
	# Read by tools/web_play.py: a scripted browser run must end with this line.
	print("TAPOWL %s level %d" % ["won" if result.won else "lost", level])
	if result.won:
		Save.record_level(level, result.stars)
		Feel.particles("confetti", self, Vector2(get_viewport_rect().size.x / 2.0,
				get_viewport_rect().size.y))
		Feel.haptic("heavy")
		Audio.play("success", 0.0)
	else:
		Feel.screen_shake(0.6)
		Feel.haptic("heavy")
		Audio.play("fail", 0.0)
	Analytics.level_end(level, result.won, result.steps)
	await get_tree().create_timer(0.9).timeout
	if result.won:
		await Ads.on_level_end(level)
	Flow.goto("result", {"level": level, "won": result.won, "steps": result.steps,
			"stars": result.get("stars", 0)})
