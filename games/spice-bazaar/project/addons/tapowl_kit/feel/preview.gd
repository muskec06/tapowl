# SPDX-License-Identifier: AGPL-3.0-or-later
# Feel preview: loops every particle preset and a button per tween preset.
# Open it as the main scene of any kit game to look at the presets.
extends Control

var _target: Label


func _ready() -> void:
	var box: VBoxContainer = UI.screen_root(self)
	_target = UI.label("Feel", "title")
	box.add_child(_target)
	for preset in ["pop", "squash", "shake", "bounce", "slide_in"]:
		box.add_child(UI.button(preset, func(): Feel.call(preset, _target)))
	box.add_child(UI.button("screen_shake", func(): Feel.screen_shake(0.8)))
	box.add_child(UI.button("hit_stop", func(): Feel.hit_stop(0.2)))
	var timer := Timer.new()
	timer.wait_time = 1.2
	timer.autostart = true
	timer.timeout.connect(_emit_all)
	add_child(timer)
	_emit_all.call_deferred()


func _emit_all() -> void:
	var size := get_viewport_rect().size
	for i in Feel.PARTICLES.size():
		var at := Vector2(size.x * (i + 1) / 4.0, size.y * 0.18)
		Feel.particles(Feel.PARTICLES[i], self, at)
