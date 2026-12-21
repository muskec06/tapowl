# SPDX-License-Identifier: AGPL-3.0-or-later
# Boot screen: the project's main scene. Save is loaded by its autoload; start the
# consent flow (UMP shows its form over the menu when required); go to menu.
extends Control


func _ready() -> void:
	if has_node("/root/Consent"):
		get_node("/root/Consent").gather.call_deferred()
	Flow.goto.call_deferred("menu")
