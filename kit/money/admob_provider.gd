# SPDX-License-Identifier: AGPL-3.0-or-later
# Ads provider over Google Mobile Ads, reached through the Android singletons of the
# pinned AdMob plugin (tools/plugins.json). It uses no plugin script, so the kit parses
# in games without the plugin; create() returns null there. Same show() as FakeAds.
# Ad unit IDs come from project settings written into the export copy by
# tools/export_android.py (store builds: GitHub Secrets; every other build: Google's
# public test IDs below). The SDK starts on the first show(), after Consent allowed it.
extends RefCounted

const CORE := "PoingGodotAdMob"
const SINGLETONS := {"interstitial": "PoingGodotAdMobInterstitialAd",
		"rewarded": "PoingGodotAdMobRewardedAd"}
const SIGNAL_PREFIX := {"interstitial": "on_interstitial_ad_", "rewarded": "on_rewarded_ad_"}
# Google's public test ad units (Android); safe to commit.
const TEST_UNITS := {"interstitial": "ca-app-pub-3940256099942544/1033173712",
		"rewarded": "ca-app-pub-3940256099942544/5224354917"}
const SETTING := "tapowl/ads/%s_unit"
const TIMEOUT := 15.0
const REQUEST_AGENT := "Godot-PoingStudios-5.1.0"

var name := "admob"
var units := {}
var _core: Object
var _plugins := {}
var _started := false
var _loaded := {}  # kind -> uid of a loaded, unshown ad


static func create() -> Object:
	if not Engine.has_singleton(CORE):
		return null
	for kind in SINGLETONS:
		if not Engine.has_singleton(SINGLETONS[kind]):
			return null
	var p = new()
	p._core = Engine.get_singleton(CORE)
	for kind in SINGLETONS:
		p._plugins[kind] = Engine.get_singleton(SINGLETONS[kind])
		p.units[kind] = str(ProjectSettings.get_setting(SETTING % kind, TEST_UNITS[kind]))
	return p


## Shows an ad; returns true when it completed (rewarded: reward earned).
func show(kind: String, placement: String, tree: SceneTree) -> bool:
	if not _plugins.has(kind):
		return false
	await _start(tree)
	var uid: int = _loaded.get(kind, -1)
	_loaded.erase(kind)
	if uid < 0:
		uid = await _load(kind, tree)
	if uid < 0:
		return false
	var plugin: Object = _plugins[kind]
	var prefix: String = SIGNAL_PREFIX[kind]
	var box := {"done": false, "earned": false, "failed": false}
	var dismissed := func(id: int):
		if id == uid:
			box.done = true
	var failed := func(id: int, _err: Dictionary):
		if id == uid:
			box.failed = true
			box.done = true
	var earned := func(id: int, _item: Dictionary):
		if id == uid:
			box.earned = true
	var sigs := [[Signal(plugin, prefix + "dismissed_full_screen_content"), dismissed],
			[Signal(plugin, prefix + "failed_to_show_full_screen_content"), failed]]
	if kind == "rewarded":
		sigs.append([Signal(plugin, "on_rewarded_ad_user_earned_reward"), earned])
	for s in sigs:
		s[0].connect(s[1])
	plugin.show(uid)
	# The player watches the ad: no timeout while it is on screen.
	while not box.done:
		await tree.process_frame
	await tree.process_frame  # the reward signal can arrive just after dismissal
	for s in sigs:
		if s[0].is_connected(s[1]):
			s[0].disconnect(s[1])
	plugin.destroy(uid)
	_warm.call_deferred(kind, tree)
	if box.failed:
		return false
	return box.earned if kind == "rewarded" else true


func _start(tree: SceneTree) -> void:
	if _started:
		return
	_started = true
	var box := {"done": false}
	var done := func(_status: Dictionary): box.done = true
	Signal(_core, "on_initialization_complete").connect(done, CONNECT_ONE_SHOT)
	_core.initialize()
	var start := Time.get_ticks_msec()
	while not box.done and Time.get_ticks_msec() - start < TIMEOUT * 1000.0:
		await tree.process_frame
	print("tapowl-ads: admob started (%s units)" % (
			"test" if units.values() == TEST_UNITS.values() else "store"))


## Loads the next ad of a kind in the background, so the next show() is instant.
func _warm(kind: String, tree: SceneTree) -> void:
	if not _loaded.has(kind):
		var uid: int = await _load(kind, tree)
		if uid >= 0:
			_loaded[kind] = uid


## Loads one ad; returns its uid, or -1 on failure or timeout.
func _load(kind: String, tree: SceneTree) -> int:
	var plugin: Object = _plugins[kind]
	var prefix: String = SIGNAL_PREFIX[kind]
	var uid: int = plugin.create()
	var box := {"done": false, "ok": false}
	var loaded := func(id: int):
		if id == uid:
			box.ok = true
			box.done = true
	var failed := func(id: int, err: Dictionary):
		if id == uid:
			push_warning("ads: %s failed to load: %s" % [kind, err.get("message", "")])
			box.done = true
	var ok_sig := Signal(plugin, prefix + "loaded")
	var fail_sig := Signal(plugin, prefix + "failed_to_load")
	ok_sig.connect(loaded)
	fail_sig.connect(failed)
	var keywords: Array[String] = []
	plugin.load(units[kind], {"mediation_extras": {}, "extras": {},
			"google_request_agent": REQUEST_AGENT}, keywords, uid)
	var start := Time.get_ticks_msec()
	while not box.done and Time.get_ticks_msec() - start < TIMEOUT * 1000.0:
		await tree.process_frame
	ok_sig.disconnect(loaded)
	fail_sig.disconnect(failed)
	return uid if box.ok else -1
