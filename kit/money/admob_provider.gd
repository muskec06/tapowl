# SPDX-License-Identifier: AGPL-3.0-or-later
# Ads provider over Google Mobile Ads, reached through the Android singletons of the
# pinned AdMob plugin (tools/plugins.json). It uses no plugin script, so the kit parses
# in games without the plugin; create() returns null there. Same show() as FakeAds.
# Ad unit IDs come from project settings written into the export copy by
# tools/export_android.py (store builds: GitHub Secrets; every other build: Google's
# public test IDs below). The SDK starts on the first prepare(), after Consent allowed it.
# prepare() loads an ad ahead of time; show() only then needs no waiting.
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
const MAX_AGE := 55.0 * 60.0  # Google drops loaded ads after an hour
const REQUEST_AGENT := "Godot-PoingStudios-5.1.0"

var name := "admob"
var units := {}
var _core: Object
var _plugins := {}
var _started := false
var _starting := false
var _loaded := {}  # kind -> {"uid", "at"} of a loaded, unshown ad
var _loading := {}
## True when the last show() could not show an ad (not: the player closed it early).
var show_failed := false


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


## True when an ad of this kind is loaded and can show without waiting.
func is_ready(kind: String) -> bool:
	if not _loaded.has(kind):
		return false
	if Time.get_unix_time_from_system() - _loaded[kind].at > MAX_AGE:
		_plugins[kind].destroy(_loaded[kind].uid)
		_loaded.erase(kind)
		return false
	return true


## Loads an ad for a later show(); a call while one is loading waits for that one.
## Returns is_ready(). At most about 30 s (SDK start and load, each with a timeout).
func prepare(kind: String, tree: SceneTree) -> bool:
	if not _plugins.has(kind):
		return false
	if _loading.has(kind):
		while _loading.has(kind):
			await tree.process_frame
		return is_ready(kind)
	if is_ready(kind):
		return true
	_loading[kind] = true
	await _start(tree)
	var uid: int = await _load(kind, tree)
	if uid >= 0:
		_loaded[kind] = {"uid": uid, "at": Time.get_unix_time_from_system()}
	_loading.erase(kind)
	return uid >= 0


## Shows an ad; returns true when it completed (rewarded: reward earned).
func show(kind: String, placement: String, tree: SceneTree) -> bool:
	show_failed = true
	if not await prepare(kind, tree):
		return false
	var uid: int = _loaded[kind].uid
	_loaded.erase(kind)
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
	prepare.call_deferred(kind, tree)  # the next ad
	show_failed = box.failed
	if box.failed:
		return false
	return box.earned if kind == "rewarded" else true


## Request configuration in the plugin's format (D-067): ads rated PG at most for everyone;
## under-age treatment (no personalized ads, no advertising ID) for players under 18.
static func request_configuration(under_age: bool) -> Dictionary:
	return {"max_ad_content_rating": "PG", "tag_for_child_directed_treatment": -1,
			"tag_for_under_age_of_consent": 1 if under_age else 0}


func _under_age(tree: SceneTree) -> bool:
	var consent := tree.root.get_node_or_null("Consent")
	return consent == null or consent.is_under_age()


func _start(tree: SceneTree) -> void:
	while _starting:
		await tree.process_frame
	if _started:
		return
	_starting = true
	var box := {"done": false}
	var done := func(_status: Dictionary): box.done = true
	Signal(_core, "on_initialization_complete").connect(done, CONNECT_ONE_SHOT)
	# Before initialize(), so that every request carries it.
	_core.set_request_configuration(request_configuration(_under_age(tree)), [])
	_core.initialize()
	var start := Time.get_ticks_msec()
	while not box.done and Time.get_ticks_msec() - start < TIMEOUT * 1000.0:
		await tree.process_frame
	_started = true
	_starting = false
	print("tapowl-ads: admob started (%s units)" % (
			"test" if units.values() == TEST_UNITS.values() else "store"))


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
	if not box.ok:
		plugin.destroy(uid)
		return -1
	return uid
