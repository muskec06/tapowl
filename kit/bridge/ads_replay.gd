# SPDX-License-Identifier: AGPL-3.0-or-later
# Headless ads replay for the monetization gate. Plays a first session of 30 levels
# (40 s each) through Ads.on_level_end, buys remove-ads at level 20, then accepts and
# declines a rewarded offer. Prints `ADS REPLAY {json}` with the ad history; the gate
# checks the rules in Python against game.json (tools/verify.py).
# Usage: godot --headless --path project --script res://addons/tapowl_kit/bridge/ads_replay.gd
extends SceneTree

const LEVELS := 30
const SECONDS_PER_LEVEL := 40.0
const BUY_AT := 20


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Ads") or not root.has_node("Flow"):
		await process_frame
	var save: Node = root.get_node("Save")
	var ads: Node = root.get_node("Ads")
	var iap: Node = root.get_node("Iap")
	save.path = "user://ads_replay_save.json"
	save.data = save.defaults()
	save.data.stats.sessions = 1
	var now := [0.0]
	ads.clock = func() -> float: return now[0]
	var bought := ""
	for level in range(1, LEVELS + 1):
		now[0] += SECONDS_PER_LEVEL
		if level == BUY_AT:
			for id in iap.products:
				bought = id
				await iap.buy(id)
				break
		await ads.on_level_end(level)
	var host := Control.new()
	root.add_child(host)
	var rewards := []
	var offered := []
	for placement in ads.rewarded_placements():
		for accept in [true, false]:
			var popup: Control = ads.offer_rewarded(host, placement, func(): rewards.append(placement))
			offered.append(placement)
			var buttons := popup.find_children("*", "Button", true, false)
			buttons[0 if accept else 1].pressed.emit()
			for i in 3:
				await process_frame
	var refused: Variant = ads.offer_rewarded(host, "not_configured", func(): rewards.append("x"))
	print("ADS REPLAY " + JSON.stringify({
		"history": ads.history, "bought": bought, "buy_at": BUY_AT,
		"seconds_per_level": SECONDS_PER_LEVEL, "levels": LEVELS,
		"quiet_seconds": ads.QUIET_SECONDS, "offered": offered, "rewards": rewards,
		"unconfigured_refused": refused == null,
	}))
	quit(0)
