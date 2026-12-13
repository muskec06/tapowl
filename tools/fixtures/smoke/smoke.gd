# SPDX-License-Identifier: AGPL-3.0-or-later
# Headless smoke script: prints a marker line and exits with code 0.
extends SceneTree


func _init() -> void:
	print("tapowl-smoke: ok %s" % Engine.get_version_info().string)
	quit(0)
