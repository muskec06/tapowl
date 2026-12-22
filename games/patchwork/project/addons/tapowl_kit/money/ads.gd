# SPDX-License-Identifier: AGPL-3.0-or-later
# Ads (autoload): the only way a game shows ads (D-008).
# Game code calls offer_rewarded() (always asks the player first) and on_level_end();
# placement rules come from res://monetization.json (written from game.json by kit_sync):
# interstitial not before first_level, then every every_levels levels, never for payers,
# and not during the first QUIET_SECONDS of the player's first session.
# Ads load ahead of time once Consent allows it. A level end never waits for an ad that
# is not loaded (it is skipped); a rewarded offer waits in a popup the player can cancel.
extends Node

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")
const Admob := preload("res://addons/tapowl_kit/money/admob_provider.gd")
const CONFIG := "res://monetization.json"
const QUIET_SECONDS := 180.0
const MIN_FIRST_LEVEL := 5

## AdMob when the plugin's Android singletons exist (store candidates, D-054), else fake.
var provider: Object = null
var config := {}
# Seconds since the session started; tests and the replay bridge replace it.
var clock: Callable = func() -> float: return Time.get_ticks_msec() / 1000.0
var history: Array = []
var _last_interstitial_level := 0
var _offer := 0  # number of the current rewarded offer; a cancelled one is outdated


func _ready() -> void:
	provider = Admob.create()
	if provider == null:
		provider = Fakes.FakeAds.new()
	config = _load_config()
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.data.stats.sessions = int(save.data.stats.sessions) + 1
		save.save_data()
	_watch_consent.call_deferred()  # Consent is a later autoload


func _watch_consent() -> void:
	var consent := get_node_or_null("/root/Consent")
	if consent != null and provider.name != "fake":
		consent.changed.connect(func(_state): preload_ads())
		if consent.gathered:
			preload_ads()


## Loads the kinds of ads this game shows, if Consent allows requests (never waits).
func preload_ads() -> void:
	var consent := get_node_or_null("/root/Consent")
	if consent != null and not consent.can_request_ads():
		return
	if not rewarded_placements().is_empty():
		provider.prepare("rewarded", get_tree())
	var payer: bool = has_node("/root/Iap") and get_node("/root/Iap").is_payer()
	if not config.get("interstitial", {}).is_empty() and not payer:
		provider.prepare("interstitial", get_tree())


func rewarded_placements() -> Array:
	return config.get("rewarded", [])


## Demo builds (web demo, Android before a real provider) run the fake provider outside
## the editor: no ad can be shown, so rewarded placements are free and nothing asks
## "watch a video?" (D-051). Tests and bots run in the editor and keep the popup.
func demo_mode() -> bool:
	return provider.name == "fake" and not OS.has_feature("editor")


## Asks "watch a video?" in a popup; on Watch shows a rewarded ad and calls on_reward
## when it completes. Returns the popup (null if the placement is not configured, or in
## demo mode, where the reward is given at once).
func offer_rewarded(parent: Node, placement: String, on_reward: Callable) -> Control:
	if not rewarded_placements().has(placement):
		push_warning("ads: rewarded placement %s not in monetization.json" % placement)
		return null
	if demo_mode():
		history.append({"kind": "rewarded", "placement": placement, "level": -1,
				"t": snappedf(clock.call(), 0.1), "ok": true, "payer": false, "demo": true})
		on_reward.call_deferred()
		return null
	var ui := get_node("/root/UI")
	return ui.popup(parent, tr("KIT_AD_OFFER"), tr("KIT_AD_REWARD_" + placement.to_upper()), [
		[tr("KIT_AD_WATCH"), func(): _rewarded(parent, placement, on_reward)],
		[tr("KIT_AD_NO"), null],
	])


## Call when a level ends; shows an interstitial when the rules allow and one is loaded
## (else it loads one for a later level and returns at once). Returns shown.
func on_level_end(level: int) -> bool:
	if demo_mode():
		return false
	var reason := interstitial_block(level)
	if reason != "":
		return false
	var consent := get_node_or_null("/root/Consent")
	if consent != null and consent.is_gathering():
		return false
	if not provider.is_ready("interstitial"):
		preload_ads()
		return false
	if not await _show("interstitial", "level_end", level):
		return false
	_last_interstitial_level = level
	return true


## Why no interstitial may show after `level` ("" when one may).
func interstitial_block(level: int) -> String:
	var rule: Dictionary = config.get("interstitial", {})
	var first := maxi(int(rule.get("first_level", MIN_FIRST_LEVEL)), MIN_FIRST_LEVEL)
	var every := maxi(int(rule.get("every_levels", 1)), 1)
	if rule.is_empty():
		return "no interstitial configured"
	if has_node("/root/Iap") and get_node("/root/Iap").is_payer():
		return "payer"
	if level < first:
		return "before first_level"
	if _last_interstitial_level > 0 and level - _last_interstitial_level < every:
		return "too soon"
	if _first_session() and clock.call() < QUIET_SECONDS:
		return "first minutes"
	return ""


func _rewarded(parent: Node, placement: String, on_reward: Callable) -> void:
	_offer += 1
	var mine := _offer
	var ui := get_node("/root/UI")
	if not provider.is_ready("rewarded"):
		var wait: Control = ui.popup(parent, tr("KIT_AD_LOADING"), "", [
			[tr("KIT_CANCEL"), func(): _offer += 1],
		])
		wait.name = "AdLoading"
		var ready := await _prepare_rewarded()
		# Cancelled, or the screen is gone: the loaded ad waits for the next offer.
		if mine != _offer or not is_instance_valid(parent) or not parent.is_inside_tree():
			return
		wait.queue_free()
		if not ready:
			ui.toast(parent, tr("KIT_AD_FAILED"), 2.0)
			return
	var earned := await _show("rewarded", placement, -1)
	if not is_instance_valid(parent) or not parent.is_inside_tree():
		return
	if earned:
		on_reward.call()
	elif provider.show_failed or _refused():
		ui.toast(parent, tr("KIT_AD_FAILED"), 2.0)


func _prepare_rewarded() -> bool:
	var consent := get_node_or_null("/root/Consent")
	if consent != null and not await consent.gather():
		return false
	return await provider.prepare("rewarded", get_tree())


func _refused() -> bool:
	return not history.is_empty() and history.back().has("refused")


func _show(kind: String, placement: String, level: int) -> bool:
	var consent := get_node_or_null("/root/Consent")
	if consent != null and not await consent.gather():
		# No ad request without consent where it is required (PROJECT.md §8).
		history.append({"kind": kind, "placement": placement, "level": level,
				"t": snappedf(clock.call(), 0.1), "ok": false, "payer": false,
				"refused": "consent"})
		return false
	var ok: bool = await provider.show(kind, placement, get_tree())
	history.append({"kind": kind, "placement": placement, "level": level,
			"t": snappedf(clock.call(), 0.1), "ok": ok,
			"payer": has_node("/root/Iap") and get_node("/root/Iap").is_payer()})
	if has_node("/root/Analytics"):
		get_node("/root/Analytics").event("ad", {"kind": kind, "placement": placement, "ok": ok})
	if OS.has_feature("editor") and provider.name == "fake" and has_node("/root/UI"):
		var scene := get_tree().current_scene
		if scene != null:
			get_node("/root/UI").toast(scene, "[test ad: %s %s]" % [kind, placement], 1.0)
	return ok


func _first_session() -> bool:
	var save := get_node_or_null("/root/Save")
	return save != null and int(save.data.stats.sessions) <= 1


func _load_config() -> Dictionary:
	if not FileAccess.file_exists(CONFIG):
		return {}
	var json := JSON.new()
	return json.data if json.parse(FileAccess.get_file_as_string(CONFIG)) == OK else {}
