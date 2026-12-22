# SPDX-License-Identifier: AGPL-3.0-or-later
# Consent (autoload): UMP-style consent before any ad request (PROJECT.md §8).
# gather() runs once per session (boot starts it): update the consent info, show the
# consent form when it is required, then Ads may request ads only if can_request_ads().
# Providers: UMP through the AdMob plugin's Android singletons when present (store
# candidates, D-054), else the scripted fake (web demos, tests, other games).
# The last known state is saved, so a failed update falls back to it.
extends Node

signal changed(state: String)

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")
const Ump := preload("res://addons/tapowl_kit/money/ump_provider.gd")
const STATES := ["unknown", "not_required", "required", "obtained"]

var provider: Object = null
## unknown | not_required | required | obtained
var state := "unknown"
var privacy_options := false
var gathered := false
var last_error := ""
var _gathering := false


func _ready() -> void:
	provider = Ump.create()
	if provider == null:
		provider = Fakes.FakeConsent.new()
	state = _saved()


## Runs the consent flow once per session; returns can_request_ads().
func gather() -> bool:
	if gathered:
		return can_request_ads()
	if _gathering:
		await changed
		return can_request_ads()
	_gathering = true
	var result: Dictionary = await provider.update(get_tree())
	if result.get("ok", false):
		last_error = ""
		var now: String = result.status
		if now == "required":
			var form: Dictionary = await provider.show_form(get_tree())
			now = form.status if form.get("ok", false) else provider.status()
			if not form.get("ok", false):
				last_error = str(form.get("error", "form failed"))
		state = now if now in STATES else "unknown"
	else:
		last_error = str(result.get("error", "update failed"))
		state = _saved()  # the last known answer still holds
	privacy_options = provider.privacy_options_required()
	gathered = true
	_gathering = false
	_store()
	print("tapowl-consent: %s via %s%s" % [state, provider.name,
			"" if last_error == "" else " (error: %s)" % last_error])
	changed.emit(state)
	return can_request_ads()


## True while the consent flow of this session is still running.
func is_gathering() -> bool:
	return _gathering


func can_request_ads() -> bool:
	return state == "not_required" or state == "obtained"


## True when the settings screen must offer "Privacy options" (UMP requirement).
func privacy_options_required() -> bool:
	return privacy_options


## Re-opens the consent choices from settings; returns true when the form was shown.
func open_privacy_options() -> bool:
	var ok: bool = await provider.show_privacy_options(get_tree())
	var now: String = provider.status()
	if now in STATES and now != "unknown":
		state = now
		_store()
		changed.emit(state)
	return ok


## Clears the session and saved state (tests, and a full data reset).
func reset() -> void:
	state = "unknown"
	privacy_options = false
	gathered = false
	last_error = ""
	_store()


func _saved() -> String:
	var save := get_node_or_null("/root/Save")
	var value := str(save.data.get("consent", "unknown")) if save != null else "unknown"
	return value if value in STATES else "unknown"


func _store() -> void:
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.data["consent"] = state
		save.save_data()
