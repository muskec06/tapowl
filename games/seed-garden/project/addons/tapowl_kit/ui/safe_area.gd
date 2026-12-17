# SPDX-License-Identifier: AGPL-3.0-or-later
# SafeArea: full-rect MarginContainer that keeps children out of notches and system bars.
extends MarginContainer

## Margins (left, top, right, bottom) in viewport units for a safe rect in screen pixels.
static func margins_for(safe: Rect2i, screen: Vector2i, viewport: Vector2) -> Array:
	if screen.x <= 0 or screen.y <= 0 or safe.size.x <= 0 or safe.size.y <= 0:
		return [0, 0, 0, 0]
	var sx := viewport.x / screen.x
	var sy := viewport.y / screen.y
	return [
		roundi(safe.position.x * sx),
		roundi(safe.position.y * sy),
		roundi((screen.x - safe.end.x) * sx),
		roundi((screen.y - safe.end.y) * sy),
	]


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	get_viewport().size_changed.connect(_update)
	_update()


func _update() -> void:
	var screen := DisplayServer.screen_get_size()
	var safe := DisplayServer.get_display_safe_area()
	if DisplayServer.get_name() == "headless" or safe.size == Vector2i.ZERO:
		safe = Rect2i(Vector2i.ZERO, screen)
	var m := margins_for(safe, screen, get_viewport_rect().size)
	var pad: int = get_node("/root/UI").space if has_node("/root/UI") else 0
	add_theme_constant_override("margin_left", m[0] + pad)
	add_theme_constant_override("margin_top", m[1] + pad)
	add_theme_constant_override("margin_right", m[2] + pad)
	add_theme_constant_override("margin_bottom", m[3] + pad)
