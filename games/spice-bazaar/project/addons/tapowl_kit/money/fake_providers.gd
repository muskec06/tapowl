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
	var show_failed := false
	## Scripted loading: not loaded until prepare() ran for load_frames; no_fill fails it.
	var loaded := true
	var load_frames := 1
	var no_fill := false

	func is_ready(_kind: String) -> bool:
		return loaded

	func prepare(_kind: String, tree: SceneTree) -> bool:
		if not loaded:
			for i in load_frames:
				await tree.process_frame
			loaded = not no_fill
		return loaded

	## Shows an ad; returns true when it completed (rewarded: reward earned).
	func show(kind: String, placement: String, tree: SceneTree) -> bool:
		await tree.process_frame
		var ok := not (fail_all or fail_next)
		fail_next = false
		show_failed = not ok
		shown.append({"kind": kind, "placement": placement, "ok": ok})
		return ok


class FakeIap:
	## Scripted store. buy() returns "purchased", "pending", "cancelled", "owned" or
	## "error"; `queue` lists results for the next buys (default "purchased"),
	## fail_next / fail_all give "error". `store_owned` is what restore() reports.
	extends RefCounted
	var name := "fake"
	var fail_next := false
	var fail_all := false
	var queue: Array = []
	var store_owned: Array = []
	var bought: Array = []

	func buy(product_id: String, tree: SceneTree) -> String:
		await tree.process_frame
		var result := "purchased"
		if fail_all or fail_next:
			result = "error"
		elif not queue.is_empty():
			result = str(queue.pop_front())
		fail_next = false
		if result == "purchased" and not store_owned.has(product_id):
			store_owned.append(product_id)
		bought.append({"product": product_id, "result": result})
		return result

	## Non-consumable ids the store says the player owns (`owned`: the saved ones).
	func restore(owned: Array, tree: SceneTree) -> Array:
		await tree.process_frame
		var out := owned.duplicate()
		for id in store_owned:
			if not out.has(id):
				out.append(id)
		return out

	func price(_product_id: String) -> String:
		return ""

	func load_prices(tree: SceneTree) -> void:
		await tree.process_frame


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
	var asks_age := false
	var under_age := false  # of the last update()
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

	func update(tree: SceneTree, for_under_age := false) -> Dictionary:
		under_age = for_under_age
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
