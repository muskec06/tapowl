# SPDX-License-Identifier: AGPL-3.0-or-later
# Boot screen: the project's main scene. Save is loaded by its autoload; go to menu.
extends Control


func _ready() -> void:
	Flow.goto.call_deferred("menu")
