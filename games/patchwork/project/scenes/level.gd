# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen: renders the board and the piece tray from the rules state and forwards
# taps (tap a piece in the tray, then a board cell; tap a placed piece to pick it up).
# Rotate, undo, restart and hint go through the rules; hint and extra undos are rewarded
# videos offered by the kit (D-002, D-026).
extends Control

const Rules := preload("res://rules/rules.gd")
const Shapes := preload("res://rules/shapes.gd")
const Generator := preload("res://rules/generator.gd")
const CELL := preload("res://art/cell.svg")
const BLOCK := preload("res://art/block.svg")
const POINTER := preload("res://art/pointer.svg")
const LINEN := preload("res://art/linen.svg")
const HOOP := preload("res://art/hoop.svg")
const BUTTON := preload("res://art/button.svg")
const HOOP_EDGE := 22  # texture px of hoop.svg kept unstretched at each side
const SHAPES := [preload("res://art/shape_0.svg"), preload("res://art/shape_1.svg"),
		preload("res://art/shape_2.svg"), preload("res://art/shape_3.svg"),
		preload("res://art/shape_4.svg"), preload("res://art/shape_5.svg"),
		preload("res://art/shape_6.svg"), preload("res://art/shape_7.svg")]
const ITEMS_JSON := "res://ui/items.json"
const UNDO_FREE := 3
const MAX_CELL := 64.0  # css px
const TRAY_BLOCK := 18.0  # css px

var rules := Rules.new()
var level := 1
var state: Dictionary
var selected := -1
var turns := {}  # piece -> index into its orientations
var undo_left := UNDO_FREE
var colors: Array = []
var board: Control
var tray: HFlowContainer
var cell_nodes: Array = []
var piece_nodes: Array = []
var undo_button: Button
var rotate_button: Button
var busy := false
var cell_size := 48.0
var pointer: TextureRect
var pointer_tween: Tween
var pointer_base := Vector2.INF
var breath: Tween


func _ready() -> void:
	level = int(Flow.params.get("level", 1))
	state = rules.new_game(level, level)
	_load_colors()
	Analytics.level_start(level)
	add_linen(self)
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
	var center := CenterContainer.new()
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(center)
	board = Control.new()
	center.add_child(board)
	tray = HFlowContainer.new()
	tray.alignment = FlowContainer.ALIGNMENT_CENTER
	tray.add_theme_constant_override("h_separation", int(10 * UI.px))
	tray.add_theme_constant_override("v_separation", int(10 * UI.px))
	box.add_child(tray)
	if state.rotate:  # only levels that allow turning get the button, under the tray
		rotate_button = UI.button(tr("ROTATE"), _on_rotate)
		rotate_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		rotate_button.custom_minimum_size.x = 160.0 * UI.px
		box.add_child(rotate_button)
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
	_build_tray()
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


## The line under the title: the tutorial on level 1, a note on the first level with
## turning or with buttons, else the goal.
static func intro_key(at: int) -> String:
	if at == 1:
		return "TUTORIAL"
	var now := Generator.params(at)
	var before := Generator.params(at - 1)
	if now.holes > 0 and before.holes == 0:
		return "BUTTONS_INTRO"
	if now.rotate and not before.rotate:
		return "TURN_INTRO"
	return "GOAL"


## The linen table under a screen: a tiled weave behind everything else.
static func add_linen(screen: Control) -> void:
	var linen := TextureRect.new()
	linen.texture = LINEN
	linen.stretch_mode = TextureRect.STRETCH_TILE
	linen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	linen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	linen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	screen.add_child(linen)


func _load_colors() -> void:
	var json := JSON.new()
	if FileAccess.file_exists(ITEMS_JSON) and json.parse(FileAccess.get_file_as_string(ITEMS_JSON)) == OK:
		for c in json.data.get("colors", []):
			colors.append(Color(c))
	if colors.is_empty():
		colors = [Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW]


func _build_board() -> void:
	var usable: float = (UI.REFERENCE_WIDTH - 32.0) / state.width
	cell_size = maxf(minf(MAX_CELL, minf(usable, 330.0 / state.height)), 48.0) * UI.px
	board.custom_minimum_size = Vector2(state.width, state.height) * cell_size
	var hoop := NinePatchRect.new()
	hoop.texture = HOOP
	hoop.patch_margin_left = HOOP_EDGE
	hoop.patch_margin_top = HOOP_EDGE
	hoop.patch_margin_right = HOOP_EDGE
	hoop.patch_margin_bottom = HOOP_EDGE
	var rim := 14.0 * UI.px
	hoop.position = -Vector2.ONE * rim
	hoop.size = board.custom_minimum_size + Vector2.ONE * 2.0 * rim
	hoop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.add_child(hoop)
	for i in state.cells.size():
		if state.cells[i] == Rules.HOLE:  # a sewn-on button: stays uncovered
			var button := _layer(BUTTON, Color.WHITE)
			button.set_anchors_preset(Control.PRESET_TOP_LEFT)
			button.position = Vector2(i % state.width, i / state.width) * cell_size
			button.size = Vector2.ONE * cell_size
			board.add_child(button)
			cell_nodes.append(null)
			continue
		var cell := Control.new()
		cell.position = Vector2(i % state.width, i / state.width) * cell_size
		cell.size = Vector2.ONE * cell_size
		cell.pivot_offset = cell.size / 2.0
		cell.mouse_filter = Control.MOUSE_FILTER_STOP
		cell.gui_input.connect(_on_cell_input.bind(i))
		cell.add_child(_layer(CELL, Color.WHITE))
		var block := Control.new()
		block.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		block.mouse_filter = Control.MOUSE_FILTER_IGNORE
		block.add_child(_layer(BLOCK, Color.WHITE))
		block.add_child(_layer(SHAPES[0], Color.WHITE))
		cell.add_child(block)
		board.add_child(cell)
		cell_nodes.append({"root": cell, "block": block})


func _build_tray() -> void:
	for i in state.pieces.size():
		var holder := Control.new()
		holder.mouse_filter = Control.MOUSE_FILTER_STOP
		holder.gui_input.connect(_on_piece_input.bind(i))
		var back := _layer(CELL, Color.WHITE)
		holder.add_child(back)
		var blocks := Control.new()
		blocks.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(blocks)
		tray.add_child(holder)
		piece_nodes.append({"root": holder, "back": back, "blocks": blocks})


func _layer(texture: Texture2D, tint: Color) -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = texture
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.modulate = tint
	return rect


func piece_color(index: int) -> Color:
	return colors[index % colors.size()]


## The orientation the player has turned a piece to (rules rotation 0..3).
func piece_rot(index: int) -> int:
	var options := Shapes.orientations(state.pieces[index], state.rotate)
	return options[turns.get(index, 0) % options.size()]


func _refresh() -> void:
	undo_button.text = tr("UNDO_N") % undo_left
	if rotate_button:
		rotate_button.disabled = selected < 0
	for i in cell_nodes.size():
		var c: Variant = cell_nodes[i]
		if c == null:
			continue
		var owner: int = state.cells[i]
		var block: Control = c.block
		block.visible = owner >= 0
		if owner >= 0:
			block.get_child(0).modulate = piece_color(owner)
			var symbol: TextureRect = block.get_child(1)
			symbol.texture = SHAPES[owner % SHAPES.size()]
	var b := TRAY_BLOCK * UI.px
	for i in piece_nodes.size():
		var p: Dictionary = piece_nodes[i]
		var holder: Control = p.root
		var blocks: Control = p.blocks
		for child in blocks.get_children():
			child.queue_free()
		var shape := Shapes.rotated(state.pieces[i], piece_rot(i))
		var size := Shapes.size_of(shape)
		var box := Vector2(maxf(size.x * b + 16.0 * UI.px, UI.min_touch),
				maxf(size.y * b + 16.0 * UI.px, UI.min_touch))
		holder.custom_minimum_size = box
		holder.pivot_offset = box / 2.0
		holder.visible = state.placed[i] == Rules.UNPLACED
		blocks.position = (box - Vector2(size) * b) / 2.0
		for cell in shape:
			var block := Control.new()
			block.position = Vector2(cell) * b
			block.size = Vector2.ONE * b
			block.mouse_filter = Control.MOUSE_FILTER_IGNORE
			block.add_child(_layer(BLOCK, piece_color(i)))
			block.add_child(_layer(SHAPES[i % SHAPES.size()], Color.WHITE))
			blocks.add_child(block)
		var back: TextureRect = p.back
		back.modulate = UI.color("accent") if i == selected else Color(1, 1, 1, 0.6)
	_place_pointer.call_deferred()


## The control the on-screen hint points at: on level 1 the piece to take, then the
## board cell to put it on; else null.
func onboarding_target() -> Control:
	if level != 1 or busy or rules.is_done(state):
		return null
	var move: Variant = rules.hint(state)
	if move == null:
		return null
	if move.y == Rules.PICK:
		return _cell_of_piece(move.x)
	if selected != move.x:
		return piece_nodes[move.x].root
	var shape := Shapes.rotated(state.pieces[move.x], move.w)
	var at: Vector2i = Vector2i(move.y, move.z) + shape[0]
	return cell_nodes[at.y * state.width + at.x].root


func _cell_of_piece(index: int) -> Control:
	var i: int = state.cells.find(index)
	return cell_nodes[i].root if i >= 0 else null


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
			rect.position.y - pointer.size.y - 10.0 * UI.px)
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


func _on_piece_input(event: InputEvent, index: int) -> void:
	if is_tap(event):
		tap_piece(index)


func _on_cell_input(event: InputEvent, index: int) -> void:
	if is_tap(event):
		tap_cell(index)


## Select a tray piece (tap it again to let go).
func tap_piece(index: int) -> void:
	if busy or rules.is_done(state) or state.placed[index] != Rules.UNPLACED:
		return
	_select(-1 if selected == index else index)
	Audio.play("tap")
	Feel.haptic("light")


## Place the selected piece over this cell, or pick up the piece lying here.
func tap_cell(index: int) -> void:
	if busy or rules.is_done(state):
		return
	var owner: int = state.cells[index]
	if selected < 0:
		if owner >= 0:
			_act(Vector4i(owner, Rules.PICK, Rules.PICK, Rules.PICK))
			_select(owner)
		else:
			Feel.shake(tray, 6.0)
			Audio.play("tap")
			Feel.haptic("medium")
		return
	var action: Variant = placement_at(selected, index)
	if action == null:
		Feel.shake(cell_nodes[index].root, 8.0)
		Audio.play("tap")
		Feel.haptic("medium")
		return
	_select(-1)
	_act(action)


## A legal placement of a piece in its current turn that covers the cell: first with the
## piece's first block on the cell, then with each other block. Null when none fits.
func placement_at(piece: int, index: int) -> Variant:
	var rot := piece_rot(piece)
	var cell := Vector2i(index % state.width, index / state.width)
	for c in Shapes.rotated(state.pieces[piece], rot):
		var at: Vector2i = cell - c
		var action := Vector4i(piece, at.x, at.y, rot)
		if rules.is_legal(state, action):
			return action
	return null


func _select(index: int) -> void:
	selected = index
	if breath != null:
		breath.kill()
		breath = null
	for p in piece_nodes:
		p.root.scale = Vector2.ONE
	_refresh()
	if index >= 0:
		breath = Feel.breathe(piece_nodes[index].root, 0.06, 0.8)


func _act(action: Vector4i) -> void:
	state = rules.apply(state, action)
	_refresh()
	if action.y == Rules.PICK:
		Audio.play("tap")
		Feel.haptic("light")
		return
	Audio.play("pop")
	Feel.haptic("light")
	for i in state.cells.size():
		if state.cells[i] == action.x:
			Feel.pop(cell_nodes[i].root, 0.12)
	if rules.is_done(state):
		Feel.particles("burst", self, board.get_global_rect().get_center())
		_finish()


func _on_rotate() -> void:
	if busy or selected < 0:
		return
	turns[selected] = turns.get(selected, 0) + 1
	_refresh()
	Feel.squash(piece_nodes[selected].root)
	Audio.play("tap")


func _on_undo() -> void:
	if busy or state.moves.is_empty():
		return
	if undo_left <= 0:
		Ads.offer_rewarded(self, "undo", func():
			undo_left += UNDO_FREE
			_refresh())
		return
	undo_left -= 1
	_select(-1)
	state = rules.undo(state)
	Audio.play("tap")
	_refresh()


func _on_restart() -> void:
	if busy:
		return
	state = rules.new_game(level, level)
	undo_left = UNDO_FREE
	turns = {}
	_select(-1)
	Feel.squash(board)


func _on_hint() -> void:
	if busy:
		return
	Ads.offer_rewarded(self, "hint", func():
		var move: Variant = rules.hint(state)
		if move == null:
			return
		if move.y == Rules.PICK:
			var cell := _cell_of_piece(move.x)
			if cell:
				Feel.bounce(cell, 12.0)
			return
		var options := Shapes.orientations(state.pieces[move.x], state.rotate)
		turns[move.x] = options.find(move.w)
		_select(move.x)
		var shape := Shapes.rotated(state.pieces[move.x], move.w)
		var at: Vector2i = Vector2i(move.y, move.z) + shape[0]
		Feel.bounce(cell_nodes[at.y * state.width + at.x].root, 12.0))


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
