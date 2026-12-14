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
	extends RefCounted
	var name := "fake"
	var answer := "granted"

	func request(tree: SceneTree) -> String:
		await tree.process_frame
		return answer
