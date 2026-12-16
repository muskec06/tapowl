# SPDX-License-Identifier: AGPL-3.0-or-later
# Browser play plan for tools/web_play.py: lays out the menu and level 1 at the 390x844
# phone size headless, then prints `PLAN {"steps":[...]}` with CSS-pixel taps that press
# Play and solve level 1 with the rules hint (tap the piece, then the cell under its first
# block), and the screenshots to take on the way.
# godot --headless --path project --script <this file> [-- --phone WxH]  (CSS px, default 390x844)
extends SceneTree

const PHONE := Vector2(390, 844)
const LEVEL := 1
const Shapes := preload("res://rules/shapes.gd")


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Flow") or not root.has_node("UI"):
		await process_frame
	var flow: Node = root.get_node("Flow")
	var phone := PHONE
	var args := OS.get_cmdline_user_args()
	var at := args.find("--phone")
	if at >= 0 and at + 1 < args.size():
		var parts: PackedStringArray = args[at + 1].split("x")
		phone = Vector2(float(parts[0]), float(parts[1]))
	var width: float = ProjectSettings.get_setting("display/window/size/viewport_width")
	var size := Vector2(width, roundf(width * phone.y / phone.x))
	var css := phone.x / width
	var steps := [{"shot": "menu"}]
	var menu := await _build(flow, "menu", size)
	for b in menu.find_children("*", "Button", true, false):
		if b.text == menu.tr("PLAY"):
			steps.append(_tap(b.get_global_rect().get_center() * css, 1500))
	steps.append({"shot": "level-start"})
	var level := await _build(flow, "level", size)
	var rules: RefCounted = level.rules
	var state: Dictionary = level.state
	var moves := 0
	while not rules.is_done(state):
		var move: Vector4i = rules.hint(state)
		# The tray reflows as pieces leave it: lay it out for this state first.
		level.state = state
		level._refresh()
		for i in 3:
			await process_frame
		steps.append(_tap(level.piece_nodes[move.x].root.get_global_rect().get_center() * css, 350))
		if moves == 1:
			steps.append({"shot": "level-mid"})
		var shape := Shapes.rotated(state.pieces[move.x], move.w)
		var cell: Vector2i = Vector2i(move.y, move.z) + shape[0]
		var node: Control = level.cell_nodes[cell.y * state.width + cell.x].root
		steps.append(_tap(node.get_global_rect().get_center() * css, 450))
		state = rules.apply(state, move)
		moves += 1
	steps.append({"wait": 3500})
	steps.append({"shot": "result"})
	print("PLAN " + JSON.stringify({"level": LEVEL, "moves": moves, "phone": [phone.x, phone.y],
			"steps": steps}))
	quit(0)


func _build(flow: Node, screen: String, size: Vector2) -> Control:
	flow.params = {"level": LEVEL}
	var viewport := SubViewport.new()
	viewport.size = Vector2i(size)
	viewport.disable_3d = true
	root.add_child(viewport)
	var holder := Control.new()
	holder.theme = root.get_node("UI").theme
	holder.size = size
	viewport.add_child(holder)
	var node: Control = load(flow.screen_path(screen)).instantiate()
	holder.add_child(node)
	for i in 4:
		await process_frame
	return node


func _tap(at: Vector2, wait_ms: int) -> Dictionary:
	return {"tap": [snappedf(at.x, 0.1), snappedf(at.y, 0.1)], "wait": wait_ms}
