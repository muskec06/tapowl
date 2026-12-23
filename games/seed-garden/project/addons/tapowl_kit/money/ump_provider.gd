# SPDX-License-Identifier: AGPL-3.0-or-later
# Consent provider over Google's User Messaging Platform, reached through the Android
# singletons of the pinned AdMob plugin (tools/plugins.json). It uses no plugin script,
# so the kit parses in games without the plugin; create() returns null there.
# Same methods as Fakes.FakeConsent. Every wait ends after TIMEOUT seconds.
extends RefCounted

const INFO := "PoingGodotAdMobConsentInformation"
const UMP := "PoingGodotAdMobUserMessagingPlatform"
const TIMEOUT := 15.0
# ConsentInformation.ConsentStatus of the plugin.
const STATUS := {0: "unknown", 1: "not_required", 2: "required", 3: "obtained"}
# DebugGeography.Values of the plugin; the setting names one (test builds only).
const GEOGRAPHY := {"": 0, "eea": 1, "not_eea": 2}
const DEBUG_SETTING := "tapowl/consent/debug_geography"

const DEBUG_UNDER_AGE := "tapowl/consent/debug_geography_under_age"

var name := "ump"
var asks_age := true
var _info: Object
var _ump: Object


static func create() -> Object:
	if not (Engine.has_singleton(INFO) and Engine.has_singleton(UMP)):
		return null
	var p = new()
	p._info = Engine.get_singleton(INFO)
	p._ump = Engine.get_singleton(UMP)
	return p


func status() -> String:
	return STATUS.get(int(_info.get_consent_status()), "unknown")


func privacy_options_required() -> bool:
	return int(_info.get_privacy_options_requirement_status()) == 2


## under_age: UMP must not ask for consent (Google's tag for under age of consent).
func update(tree: SceneTree, under_age := false) -> Dictionary:
	var geo := str(ProjectSettings.get_setting(DEBUG_UNDER_AGE if under_age else DEBUG_SETTING, ""))
	var debug = null
	if GEOGRAPHY.get(geo, 0) != 0:
		debug = {"debug_geography": GEOGRAPHY[geo], "test_device_hashed_ids": {}}
	var box := {"done": false, "error": ""}
	var ok_cb := func(): box.done = true
	var fail_cb := func(err: Dictionary):
		box.error = str(err.get("message", "update failed"))
		box.done = true
	Signal(_info, "on_consent_info_updated_success").connect(ok_cb, CONNECT_ONE_SHOT)
	Signal(_info, "on_consent_info_updated_failure").connect(fail_cb, CONNECT_ONE_SHOT)
	_info.update({"tag_for_under_age_of_consent": under_age, "consent_debug_settings": debug})
	await _wait(tree, box)
	_disconnect(Signal(_info, "on_consent_info_updated_success"), ok_cb)
	_disconnect(Signal(_info, "on_consent_info_updated_failure"), fail_cb)
	if not box.done:
		return {"ok": false, "error": "update timed out"}
	if box.error != "":
		return {"ok": false, "error": box.error}
	return {"ok": true, "status": status()}


## Loads and shows the consent form (only called when the status is "required").
func show_form(tree: SceneTree) -> Dictionary:
	if not bool(_info.get_is_consent_form_available()):
		return {"ok": false, "error": "no consent form available", "status": status()}
	var box := {"done": false, "error": "", "uid": -1}
	var loaded := func(uid: int):
		box.uid = uid
		box.done = true
	var load_failed := func(err: Dictionary):
		box.error = str(err.get("message", "form load failed"))
		box.done = true
	Signal(_ump, "on_consent_form_load_success_listener").connect(loaded, CONNECT_ONE_SHOT)
	Signal(_ump, "on_consent_form_load_failure_listener").connect(load_failed, CONNECT_ONE_SHOT)
	_ump.load_consent_form()
	await _wait(tree, box)
	_disconnect(Signal(_ump, "on_consent_form_load_success_listener"), loaded)
	_disconnect(Signal(_ump, "on_consent_form_load_failure_listener"), load_failed)
	if not box.done or box.error != "":
		return {"ok": false, "error": box.error if box.error != "" else "form load timed out",
				"status": status()}
	var shown := {"done": false, "error": ""}
	var dismissed := func(uid: int, err: Dictionary):
		if uid == box.uid:
			shown.error = str(err.get("message", "")) if not err.is_empty() else ""
			shown.done = true
	Signal(_ump, "on_consent_form_dismissed").connect(dismissed)
	_ump.show(box.uid)
	# The player reads the form: no timeout while it is on screen.
	await _wait(tree, shown, 0.0)
	_disconnect(Signal(_ump, "on_consent_form_dismissed"), dismissed)
	if shown.error != "":
		return {"ok": false, "error": shown.error, "status": status()}
	return {"ok": true, "status": status()}


func show_privacy_options(tree: SceneTree) -> bool:
	var box := {"done": false, "error": ""}
	var dismissed := func(err: Dictionary):
		box.error = str(err.get("message", "")) if not err.is_empty() else ""
		box.done = true
	Signal(_ump, "on_privacy_options_form_dismissed_listener").connect(dismissed, CONNECT_ONE_SHOT)
	_ump.show_privacy_options_form()
	await _wait(tree, box, 0.0)
	_disconnect(Signal(_ump, "on_privacy_options_form_dismissed_listener"), dismissed)
	return box.done and box.error == ""


## Waits until box.done, at most `limit` seconds (0: no limit).
func _wait(tree: SceneTree, box: Dictionary, limit := TIMEOUT) -> void:
	var start := Time.get_ticks_msec()
	while not box.done and (limit <= 0.0 or Time.get_ticks_msec() - start < limit * 1000.0):
		await tree.process_frame


func _disconnect(sig: Signal, cb: Callable) -> void:
	if sig.is_connected(cb):
		sig.disconnect(cb)
