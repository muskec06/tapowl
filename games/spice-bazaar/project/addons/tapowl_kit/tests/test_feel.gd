# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit feel test: godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_feel.gd
extends SceneTree

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Feel") or not root.has_node("Save"):
		await process_frame
	var feel: Node = root.get_node("Feel")
	var save: Node = root.get_node("Save")
	save.data.settings.reduce_motion = false
	var node := Control.new()
	node.size = Vector2(100, 50)
	node.position = Vector2(10, 20)
	root.add_child(node)

	for preset in ["pop", "squash", "shake", "bounce", "slide_in"]:
		var t: Tween = feel.call(preset, node)
		check(t != null and t.is_valid(), "%s returns a tween" % preset)
		await t.finished
		check(node.scale.is_equal_approx(Vector2.ONE), "%s restores scale" % preset)
		check(node.position.is_equal_approx(Vector2(10, 20)), "%s restores position" % preset)

	# Repeated taps: a preset started mid-flight keeps the rest value (no creep).
	for preset in ["bounce", "shake", "slide_in", "pop", "squash"]:
		var last: Tween
		for i in 6:
			last = feel.call(preset, node)
			await create_timer(0.05).timeout
		await last.finished
		check(node.position.is_equal_approx(Vector2(10, 20)), "repeated %s keeps position" % preset)
		check(node.scale.is_equal_approx(Vector2.ONE), "repeated %s keeps scale" % preset)

	for preset in ["drift", "breathe"]:
		var loop: Tween = feel.call(preset, node, Vector2(0, -6) if preset == "drift" else 0.05, 0.1)
		check(loop != null and loop.is_valid(), "%s returns a tween" % preset)
		await create_timer(0.35).timeout
		check(loop.is_valid() and loop.is_running(), "%s keeps looping" % preset)
		loop.kill()
		node.position = Vector2(10, 20)
		node.scale = Vector2.ONE

	for kind in feel.PARTICLES:
		var p: CPUParticles2D = feel.particles(kind, root, Vector2(50, 50))
		check(p != null and p.emitting and p.get_parent() == root, "%s emits" % kind)
	await create_timer(2.6).timeout
	check(root.find_children("*", "CPUParticles2D", false, false).is_empty(), "particles freed")

	feel.screen_shake(1.0)
	await process_frame
	await process_frame
	check(feel.shake_offset() != Vector2.ZERO, "screen shake moves the canvas")
	await create_timer(0.8).timeout
	check(feel.shake_offset().length() < 0.01, "screen shake decays")

	feel.hit_stop(0.1)
	check(Engine.time_scale < 1.0, "hit stop slows time")
	await create_timer(0.3, true, false, true).timeout
	check(is_equal_approx(Engine.time_scale, 1.0), "hit stop restores time")

	check(not feel.haptic("heavy"), "no haptics on desktop/headless")

	save.data.settings.reduce_motion = true
	check(feel.pop(node) == null and node.scale == Vector2.ONE, "reduce motion skips tweens")
	check(feel.drift(node) == null and feel.breathe(node) == null, "reduce motion skips idle life")
	feel.screen_shake(1.0)
	await process_frame
	check(feel.shake_offset() == Vector2.ZERO, "reduce motion skips screen shake")
	var few: CPUParticles2D = feel.particles("confetti", root, Vector2.ZERO)
	check(few.amount < 60, "reduce motion thins particles")
	save.data.settings.reduce_motion = false

	node.queue_free()
	if failures.is_empty():
		print("KIT FEEL PASS")
	else:
		for f in failures:
			printerr("KIT FEEL FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
