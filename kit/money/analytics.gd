# SPDX-License-Identifier: AGPL-3.0-or-later
# Analytics (autoload): events through a provider; fake provider keeps them in memory.
extends Node

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")

var provider: Object = Fakes.FakeAnalytics.new()


func event(name: String, params := {}) -> void:
	provider.send(name, params)


func level_start(level: int) -> void:
	event("level_start", {"level": level})


func level_end(level: int, won: bool, steps: int) -> void:
	event("level_end", {"level": level, "won": won, "steps": steps})
