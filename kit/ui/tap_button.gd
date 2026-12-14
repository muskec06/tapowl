# SPDX-License-Identifier: AGPL-3.0-or-later
# Button with press feedback: shrinks while held (pressed color comes from the theme).
extends Button

const PRESSED_SCALE := 0.94
const TIME := 0.08


func _ready() -> void:
	resized.connect(func(): pivot_offset = size / 2)
	button_down.connect(_to.bind(PRESSED_SCALE))
	button_up.connect(_to.bind(1.0))


func _to(target: float) -> void:
	var tween := create_tween()
	tween.tween_property(self, "scale", Vector2.ONE * target, TIME)
