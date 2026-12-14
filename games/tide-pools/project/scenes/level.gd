# SPDX-License-Identifier: AGPL-3.0-or-later
# Level screen: renders tubes and items from the rules state and forwards taps
# (select a tube, then tap a target). Undo, restart and hint go through the rules;
# hint and extra undos are rewarded videos offered by the kit (D-002, D-026).
extends Control

const Rules := preload("res://rules/rules.gd")
const Generator := preload("res://rules/generator.gd")
const ITEM := preload("res://art/item.svg")
const TUBE := preload("res://art/pool.svg")
const GATE := preload("res://art/gate.svg")
const SAND := preload("res://art/sand.svg")
const WAVES := preload("res://art/waves.svg")
## Backdrop tint per 10 levels: dawn, morning, noon, afternoon, dusk, night tide.
const BEACH_TINTS := ["#7fd6d0", "#8fd3f0", "#a5e6c8", "#f2d79b", "#f5b08f", "#9fb4f0"]
const POINTER := preload("res://art/pointer.svg")
const SHAPES := [preload("res://art/shape_0.svg"), preload("res://art/shape_1.svg"),
		preload("res://art/shape_2.svg"), preload("res://art/shape_3.svg"),
		preload("res://art/shape_4.svg"), preload("res://art/shape_5.svg"),
		preload("res://art/shape_6.svg"), preload("res://art/shape_7.svg")]
const ITEMS_JSON := "res://ui/items.json"
const UNDO_FREE := 3
const PER_ROW := 5

var rules := Rules.new()
var level := 1
var state: Dictionary
var selected := -1
var undo_left := UNDO_FREE
var colors: Array = []
var hidden_color := Color("#55607a")
var grid: VBoxContainer
var tube_nodes: Array = []
var undo_button: Button
var busy := false
var pointer: TextureRect
var pointer_tween: Tween
var pointer_base := Vector2.INF


func _ready() -> void:
	level = int(Flow.params.get("level", 1))
	state = rules.new_game(level, level)
	_load_colors()
	Analytics.level_start(level)
	_add_backdrop()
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
	var goal := UI.label(tr(_intro_key()), "body", true)
	goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(goal)
	grid = VBoxContainer.new()
	grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	grid.alignment = BoxContainer.ALIGNMENT_CENTER
	grid.add_theme_constant_override("separation", int(24 * UI.px))
	box.add_child(grid)
	var bar := HBoxContainer.new()
	bar.alignment = BoxContainer.ALIGNMENT_CENTER
	bar.add_theme_constant_override("separation", int(8 * UI.px))
	box.add_child(bar)
	undo_button = UI.button("", _on_undo)
	for b in [undo_button, UI.button(tr("RESTART"), _on_restart), UI.button(tr("HINT"), _on_hint)]:
		b.custom_minimum_size.x = UI.min_touch
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		bar.add_child(b)
	_build_tubes()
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


## Waves and sand along the bottom; the tint changes every 10 levels (visible progress).
func _add_backdrop() -> void:
	var waves := TextureRect.new()
	waves.texture = WAVES
	waves.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	waves.stretch_mode = TextureRect.STRETCH_SCALE
	waves.mouse_filter = Control.MOUSE_FILTER_IGNORE
	waves.anchor_left = -0.05
	waves.anchor_right = 1.05
	waves.anchor_top = 0.62
	waves.anchor_bottom = 1.0
	var band := clampi((level - 1) / 10, 0, BEACH_TINTS.size() - 1)
	waves.modulate = Color(BEACH_TINTS[band])
	add_child(waves)
	if not Feel.reduce_motion():
		var sway := waves.create_tween().set_loops()
		sway.tween_property(waves, "position:x", 10.0 * UI.px, 2.4).as_relative() \
				.set_trans(Tween.TRANS_SINE)
		sway.tween_property(waves, "position:x", -10.0 * UI.px, 2.4).as_relative() \
				.set_trans(Tween.TRANS_SINE)


## The line under the title: a tutorial or a new-mechanic note on its first level.
func _intro_key() -> String:
	if level == 1:
		return "TUTORIAL"
	if level == Generator.HIDDEN_FROM:
		return "BURIED"
	if level == Generator.GATE_FROM:
		return "GATE"
	return "GOAL"


func _load_colors() -> void:
	var json := JSON.new()
	if FileAccess.file_exists(ITEMS_JSON) and json.parse(FileAccess.get_file_as_string(ITEMS_JSON)) == OK:
		for c in json.data.get("colors", []):
			colors.append(Color(c))
		hidden_color = Color(json.data.get("hidden", "#55607a"))
	if colors.is_empty():
		colors = [Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW]


func _build_tubes() -> void:
	var n: int = state.containers.size()
	var rows := 1 if n <= PER_ROW else 2
	var per_row := ceili(float(n) / rows)
	var gap := 10.0 * UI.px
	var usable := (UI.REFERENCE_WIDTH - 32.0) * UI.px
	var width := minf(64.0 * UI.px, (usable - gap * (per_row - 1)) / per_row)
	width = maxf(width, UI.min_touch)
	var item := width - 10.0 * UI.px
	var row: HBoxContainer
	for i in n:
		if i % per_row == 0:
			row = HBoxContainer.new()
			row.alignment = BoxContainer.ALIGNMENT_CENTER
			row.add_theme_constant_override("separation", int(gap))
			grid.add_child(row)
		var tube := Control.new()
		tube.custom_minimum_size = Vector2(width, item * state.capacity + 22.0 * UI.px)
		tube.mouse_filter = Control.MOUSE_FILTER_STOP
		tube.gui_input.connect(_on_tube_input.bind(i))
		var glass := NinePatchRect.new()
		glass.texture = TUBE
		glass.patch_margin_left = 12
		glass.patch_margin_right = 12
		glass.patch_margin_top = 8
		glass.patch_margin_bottom = 40
		glass.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		glass.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tube.add_child(glass)
		var stack := Control.new()
		stack.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tube.add_child(stack)
		row.add_child(tube)
		var gate := TextureRect.new()
		gate.texture = GATE
		gate.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		gate.stretch_mode = TextureRect.STRETCH_SCALE
		gate.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		gate.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tube.add_child(gate)
		tube_nodes.append({"root": tube, "glass": glass, "stack": stack, "item": item,
				"gate": gate})


func _item_node(color_index: int, size: float) -> Control:
	var node := Control.new()
	node.size = Vector2(size, size)
	node.pivot_offset = node.size / 2.0
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var layers: Array = [ITEM]
	layers.append(SHAPES[color_index % SHAPES.size()] if color_index >= 0 else SAND)
	for texture in layers:
		var rect := TextureRect.new()
		rect.texture = texture
		rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		node.add_child(rect)
	var base: TextureRect = node.get_child(0)
	base.modulate = hidden_color if color_index < 0 else colors[color_index % colors.size()]
	return node


func _refresh() -> void:
	undo_button.text = tr("UNDO_N") % undo_left
	for i in tube_nodes.size():
		var t: Dictionary = tube_nodes[i]
		var stack: Control = t.stack
		for child in stack.get_children():
			child.queue_free()
		var size: float = t.item
		var shown: Array = rules.visible_items(state, i)
		var lift := _top_run(i) if i == selected else 0
		for j in shown.size():
			var node := _item_node(shown[j], size)
			var y: float = t.root.custom_minimum_size.y - 10.0 * UI.px - size * (j + 1)
			if j >= shown.size() - lift:
				y -= 18.0 * UI.px
			node.position = Vector2((t.root.custom_minimum_size.x - size) / 2.0, y)
			stack.add_child(node)
		var glass: NinePatchRect = t.glass
		glass.modulate = UI.color("accent") if i == selected else Color.WHITE
		var gate: TextureRect = t.gate
		gate.visible = state.locked[i]
	_place_pointer.call_deferred()


## The control the on-screen hint points at: on level 1 the tube to tap next, else null.
func onboarding_target() -> Control:
	if level != 1 or busy or rules.is_done(state):
		return null
	var move: Variant = rules.hint(state)
	if move == null:
		return null
	if selected < 0:
		return tube_nodes[move.x].root
	return tube_nodes[move.y if selected == move.x else selected].root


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
			rect.position.y - pointer.size.y - 22.0 * UI.px)
	if at.distance_to(pointer_base) < 1.0:
		return
	pointer_base = at
	if pointer_tween != null:
		pointer_tween.kill()
	pointer.position = at
	if not Feel.reduce_motion():
		pointer_tween = pointer.create_tween().set_loops()
		pointer_tween.tween_property(pointer, "position:y", at.y - 8.0 * UI.px, 0.35)
		pointer_tween.tween_property(pointer, "position:y", at.y, 0.35)


## The layout settles over the first frames (and on resize): keep the pointer on target.
func _process(_delta: float) -> void:
	if level == 1:
		_place_pointer()


func _top_run(i: int) -> int:
	var c: Array = state.containers[i]
	var run := 0
	for j in range(c.size() - 1, -1, -1):
		if c[j] != c.back():
			break
		run += 1
	return run


func _on_tube_input(event: InputEvent, index: int) -> void:
	if is_tap(event):
		tap(index)


## True once per press: a touch, or a real mouse click. Godot also sends a mouse
## click emulated from each touch (device DEVICE_ID_EMULATION); counting both would
## select a tube and deselect it again on phones.
static func is_tap(event: InputEvent) -> bool:
	if event is InputEventScreenTouch:
		return event.pressed
	return event is InputEventMouseButton and event.pressed \
			and event.button_index == MOUSE_BUTTON_LEFT \
			and event.device != InputEvent.DEVICE_ID_EMULATION


## Select a tube or move the selected run onto it.
func tap(index: int) -> void:
	if busy or rules.is_done(state):
		return
	if state.locked[index]:
		selected = -1
		Ads.offer_rewarded(self, "extra_container", func():
			state = rules.unlock(state, index)
			Audio.play("success", 0.0)
			_refresh()
			Feel.pop(tube_nodes[index].root, 0.2))
		_refresh()
		return
	if selected < 0:
		if not state.containers[index].is_empty() and not state.locked[index]:
			selected = index
			Audio.play("tap")
			Feel.haptic("light")
		_refresh()
		return
	var from := selected
	selected = -1
	if from == index:
		_refresh()
		return
	if rules.move_amount(state, from, index) == 0:
		_refresh()
		Feel.shake(tube_nodes[index].root, 8.0)
		Feel.haptic("medium")
		return
	var before: Array = rules.complete_tubes(state)
	state = rules.apply(state, Vector2i(from, index))
	_refresh()
	Audio.play("pop")
	var stack: Control = tube_nodes[index].stack
	for child in stack.get_children():
		if not child.is_queued_for_deletion():
			Feel.pop(child, 0.1)
	for done in rules.complete_tubes(state):
		if not before.has(done):
			var root: Control = tube_nodes[done].root
			Feel.particles("burst", self, root.get_global_rect().get_center())
			Feel.haptic("medium")
	if rules.is_done(state):
		_finish()


func _on_undo() -> void:
	if busy or state.moves.is_empty():
		return
	if undo_left <= 0:
		Ads.offer_rewarded(self, "undo", func():
			undo_left += UNDO_FREE
			_refresh())
		return
	undo_left -= 1
	selected = -1
	state = rules.undo(state)
	Audio.play("tap")
	_refresh()


func _on_restart() -> void:
	if busy:
		return
	selected = -1
	state = rules.new_game(level, level)
	undo_left = UNDO_FREE
	_refresh()
	Feel.squash(grid)


func _on_hint() -> void:
	if busy:
		return
	Ads.offer_rewarded(self, "hint", func():
		var move: Variant = rules.hint(state)
		if move == null:
			return
		selected = move.x
		_refresh()
		Feel.bounce(tube_nodes[move.y].root, 16.0))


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
