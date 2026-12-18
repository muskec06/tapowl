# SPDX-License-Identifier: AGPL-3.0-or-later
# Fake providers used until the release phase (D-008). Instant success by default;
# tests set fail_next or fail_all. Real providers (Phase 7) keep the same methods.
extends RefCounted


class FakeAds:
	extends RefCounted
	var name := "fake"
	var fail_next := false
	var fail_all := false
	var shown: Array = []

	## Shows an ad; returns true when it completed (rewarded: reward earned).
	func show(kind: String, placement: String, tree: SceneTree) -> bool:
		await tree.process_frame
		var ok := not (fail_all or fail_next)
		fail_next = false
		shown.append({"kind": kind, "placement": placement, "ok": ok})
		return ok


class FakeIap:
	extends RefCounted
	var name := "fake"
	var fail_next := false
	var fail_all := false

	func buy(product_id: String, tree: SceneTree) -> bool:
		await tree.process_frame
		var ok := not (fail_all or fail_next)
		fail_next = false
		return ok

	## Returns the non-consumable ids the store says the player owns.
	func restore(owned: Array, tree: SceneTree) -> Array:
		await tree.process_frame
		return owned.duplicate()


class FakeAnalytics:
	extends RefCounted
	var name := "fake"
	var events: Array = []

	func send(event: String, params: Dictionary) -> void:
		events.append({"event": event, "params": params})
		if events.size() > 500:
			events.pop_front()


class FakeConsent:
	## Scripted UMP: geography "not_eea" (no form) or "eea" (form until answered).
	## answer: the status the form leaves ("obtained", or "required" when dismissed).
	extends RefCounted
	var name := "fake"
	var geography := "not_eea"
	var answer := "obtained"
	var fail_update := false
	var fail_form := false
	var forms_shown := 0
	var privacy_opened := 0
	var _answered := ""

	func status() -> String:
		if geography != "eea":
			return "not_required"
		return _answered if _answered != "" else "required"

	func privacy_options_required() -> bool:
		return geography == "eea"

	func update(tree: SceneTree) -> Dictionary:
		await tree.process_frame
		if fail_update:
			return {"ok": false, "error": "fake update error"}
		return {"ok": true, "status": status()}

	func show_form(tree: SceneTree) -> Dictionary:
		await tree.process_frame
		forms_shown += 1
		if fail_form:
			return {"ok": false, "error": "fake form error", "status": status()}
		_answered = answer
		return {"ok": true, "status": status()}

	func show_privacy_options(tree: SceneTree) -> bool:
		await tree.process_frame
		privacy_opened += 1
		_answered = answer
		return true
