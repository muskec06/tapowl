# SPDX-License-Identifier: AGPL-3.0-or-later
# Feel (autoload): tween presets, hit-stop, screen shake, particle presets, haptics.
# Tween presets return the Tween, or null when "reduce motion" is on (node unchanged).
# Works on Control and Node2D (anything with position, scale and rotation).
# A one-shot preset started while another one-shot still moves the same property of the
# same node stops it and keeps its rest value, so repeated taps never make a node creep.
extends Node

const HAPTIC_MS := {"light": 12, "medium": 25, "heavy": 45}
const PARTICLES := ["sparkle", "burst", "confetti"]

var shake_strength := 0.0
var _trauma := 0.0
var _shake_offset := Vector2.ZERO
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func reduce_motion() -> bool:
	var save := get_node_or_null("/root/Save")
	return save != null and bool(save.setting("reduce_motion"))


# --- tween presets --------------------------------------------------------------

func pop(node: CanvasItem, amount := 0.15, time := 0.18) -> Tween:
	if reduce_motion():
		return null
	_center_pivot(node)
	var base := _rest(node, "scale")
	var t := node.create_tween()
	t.tween_property(node, "scale", base * (1.0 + amount), time * 0.4) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(node, "scale", base, time * 0.6).set_trans(Tween.TRANS_BACK) \
			.set_ease(Tween.EASE_OUT)
	return _track(node, "scale", t, base)


func squash(node: CanvasItem, amount := 0.2, time := 0.22) -> Tween:
	if reduce_motion():
		return null
	_center_pivot(node)
	var base := _rest(node, "scale")
	var t := node.create_tween()
	t.tween_property(node, "scale", base * Vector2(1 + amount, 1 - amount), time * 0.3)
	t.tween_property(node, "scale", base * Vector2(1 - amount * 0.5, 1 + amount * 0.5), time * 0.3)
	t.tween_property(node, "scale", base, time * 0.4).set_trans(Tween.TRANS_ELASTIC) \
			.set_ease(Tween.EASE_OUT)
	return _track(node, "scale", t, base)


## Moves the node from position + offset to its current position.
func slide_in(node: CanvasItem, offset := Vector2(0, 80), time := 0.3) -> Tween:
	if reduce_motion():
		return null
	var target := _rest(node, "position")
	node.position = target + offset
	var t := node.create_tween()
	t.tween_property(node, "position", target, time).set_trans(Tween.TRANS_CUBIC) \
			.set_ease(Tween.EASE_OUT)
	return _track(node, "position", t, target)


func shake(node: CanvasItem, strength := 12.0, time := 0.3, steps := 6) -> Tween:
	if reduce_motion():
		return null
	var base := _rest(node, "position")
	var t := node.create_tween()
	for i in range(steps):
		var fade := 1.0 - float(i) / steps
		var dir := 1.0 if i % 2 == 0 else -1.0
		t.tween_property(node, "position", base + Vector2(strength * fade * dir, 0), time / steps)
	t.tween_property(node, "position", base, time / steps)
	return _track(node, "position", t, base)


func bounce(node: CanvasItem, height := 30.0, time := 0.4) -> Tween:
	if reduce_motion():
		return null
	var base := _rest(node, "position")
	var t := node.create_tween()
	t.tween_property(node, "position", base - Vector2(0, height), time * 0.4) \
			.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(node, "position", base, time * 0.6).set_trans(Tween.TRANS_BOUNCE) \
			.set_ease(Tween.EASE_OUT)
	return _track(node, "position", t, base)


## Idle life: a looping, gentle back-and-forth move by `offset` from the current position
## (sine in and out, `time` seconds each way). Kill the tween to stop it.
func drift(node: CanvasItem, offset := Vector2(0, -8), time := 1.2) -> Tween:
	if reduce_motion():
		return null
	var base: Vector2 = node.position
	var t := node.create_tween().set_loops()
	t.tween_property(node, "position", base + offset, time).set_trans(Tween.TRANS_SINE) \
			.set_ease(Tween.EASE_IN_OUT)
	t.tween_property(node, "position", base, time).set_trans(Tween.TRANS_SINE) \
			.set_ease(Tween.EASE_IN_OUT)
	return t


## Idle life: a looping, slow scale pulse around the center (1 + amount at the peak).
func breathe(node: CanvasItem, amount := 0.04, time := 1.6) -> Tween:
	if reduce_motion():
		return null
	_center_pivot(node)
	var t := node.create_tween().set_loops()
	t.tween_property(node, "scale", Vector2.ONE * (1.0 + amount), time) \
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(node, "scale", Vector2.ONE, time).set_trans(Tween.TRANS_SINE) \
			.set_ease(Tween.EASE_IN_OUT)
	return t


## The rest value of a property for a new one-shot preset: the current value, or, while
## an earlier one-shot still runs on it, that preset's rest value (the earlier one stops).
func _rest(node: CanvasItem, property: String) -> Vector2:
	var meta := "_feel_" + property
	var last: Variant = node.get_meta(meta) if node.has_meta(meta) else null
	if last is Array and last[0] is Tween and last[0].is_valid() and last[0].is_running():
		last[0].kill()
		return last[1]
	return node.get(property)


func _track(node: CanvasItem, property: String, t: Tween, rest: Vector2) -> Tween:
	node.set_meta("_feel_" + property, [t, rest])
	return t


func _center_pivot(node: CanvasItem) -> void:
	if node is Control:
		node.pivot_offset = node.size / 2


# --- time and screen -----------------------------------------------------------

## Freezes game time briefly for impact; real time keeps running.
func hit_stop(seconds := 0.06, time_scale := 0.05) -> void:
	if reduce_motion() or seconds <= 0:
		return
	Engine.time_scale = time_scale
	await get_tree().create_timer(seconds, true, false, true).timeout
	Engine.time_scale = 1.0


## Adds trauma (0..1); full trauma decays to calm in about 0.55 s.
func screen_shake(trauma := 0.5, strength := 24.0) -> void:
	if reduce_motion():
		return
	_trauma = clampf(_trauma + trauma, 0.0, 1.0)
	shake_strength = strength


func shake_offset() -> Vector2:
	return _shake_offset


func _process(delta: float) -> void:
	if _trauma <= 0.0 and _shake_offset == Vector2.ZERO:
		return
	_trauma = maxf(0.0, _trauma - delta * 1.8)
	var power := _trauma * _trauma * shake_strength
	_shake_offset = Vector2(_rng.randf_range(-1, 1), _rng.randf_range(-1, 1)) * power
	get_tree().root.canvas_transform = Transform2D(0.0, _shake_offset)


# --- particles -----------------------------------------------------------------

## One-shot particle preset at `at` (local to parent); frees itself when done.
func particles(kind: String, parent: Node, at: Vector2) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.one_shot = true
	p.explosiveness = 0.9
	p.position = at
	var px: float = get_node("/root/UI").px if has_node("/root/UI") else 1.0
	var colors := _palette_colors()
	var ramp := Gradient.new()
	ramp.colors = PackedColorArray(colors)
	ramp.offsets = PackedFloat32Array(range(colors.size()).map(
			func(i): return float(i) / max(colors.size() - 1, 1)))
	p.color_initial_ramp = ramp
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	p.color_ramp = fade
	match kind:
		"sparkle":
			p.amount = 14
			p.lifetime = 0.7
			p.explosiveness = 0.6
			p.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
			p.emission_sphere_radius = 30 * px
			p.direction = Vector2.UP
			p.spread = 180
			p.gravity = Vector2(0, -20 * px)
			p.initial_velocity_min = 10 * px
			p.initial_velocity_max = 30 * px
			p.scale_amount_min = 3 * px
			p.scale_amount_max = 6 * px
		"burst":
			p.amount = 28
			p.lifetime = 0.6
			p.spread = 180
			p.gravity = Vector2.ZERO
			p.initial_velocity_min = 120 * px
			p.initial_velocity_max = 220 * px
			p.damping_min = 150 * px
			p.damping_max = 250 * px
			p.scale_amount_min = 3 * px
			p.scale_amount_max = 7 * px
		"confetti":
			p.amount = 60
			p.lifetime = 2.2
			p.direction = Vector2.UP
			p.spread = 50
			p.gravity = Vector2(0, 260 * px)
			p.initial_velocity_min = 220 * px
			p.initial_velocity_max = 380 * px
			p.angular_velocity_min = -360
			p.angular_velocity_max = 360
			p.angle_min = 0
			p.angle_max = 360
			p.scale_amount_min = 4 * px
			p.scale_amount_max = 8 * px
		_:
			push_error("feel: unknown particle preset %s" % kind)
			p.free()
			return null
	if reduce_motion():
		p.amount = maxi(4, p.amount / 3)
	parent.add_child(p)
	p.emitting = true
	p.finished.connect(p.queue_free)
	return p


func _palette_colors() -> Array:
	var ui := get_node_or_null("/root/UI")
	if ui == null:
		return [Color.WHITE, Color.GOLD]
	return [ui.color("primary"), ui.color("accent"), ui.color("text"), ui.color("danger")]


# --- haptics -------------------------------------------------------------------

## Vibrates on phones when the haptics setting is on; returns whether it did.
func haptic(kind := "light") -> bool:
	var save := get_node_or_null("/root/Save")
	if save != null and not bool(save.setting("haptics")):
		return false
	if not (OS.has_feature("android") or OS.has_feature("ios")):
		return false
	Input.vibrate_handheld(HAPTIC_MS.get(kind, 12))
	return true
