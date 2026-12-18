# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit money test (ads, iap, analytics, consent with fake providers):
# godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_money.gd
extends SceneTree

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")

var failures: Array[String] = []


func check(ok: bool, what: String) -> void:
	if not ok:
		failures.append(what)


func _init() -> void:
	_run.call_deferred()


func _run() -> void:
	while not root.has_node("Ads") or not root.has_node("Flow"):
		await process_frame
	var save: Node = root.get_node("Save")
	var ads: Node = root.get_node("Ads")
	var iap: Node = root.get_node("Iap")
	var consent: Node = root.get_node("Consent")
	var analytics: Node = root.get_node("Analytics")
	save.path = "user://kit_money_test.json"
	save.data = save.defaults()
	save.data.stats.sessions = 1

	consent.reset()
	check(consent.state == "unknown" and not consent.can_request_ads(), "consent starts unknown")
	# Not required (outside the EEA): no form, ads allowed, no privacy entry.
	check(await consent.gather() and consent.state == "not_required", "not required allows ads")
	check(consent.provider.forms_shown == 0 and not consent.privacy_options_required(),
			"no form and no privacy options when not required")
	# Required: the form shows once; the answer is saved; privacy options are offered.
	var fake: Object = Fakes.FakeConsent.new()
	fake.geography = "eea"
	consent.provider = fake
	consent.reset()
	check(await consent.gather() and consent.state == "obtained" and fake.forms_shown == 1,
			"required shows the form once")
	check(save.data.consent == "obtained" and consent.privacy_options_required(), "saved, privacy")
	consent.gathered = false
	check(await consent.gather() and fake.forms_shown == 1, "answered form is not shown again")
	# Dismissed form: ads stay refused.
	fake = Fakes.FakeConsent.new()
	fake.geography = "eea"
	fake.answer = "required"
	consent.provider = fake
	consent.reset()
	check(not await consent.gather() and consent.state == "required", "dismissed form refuses ads")
	var before: int = ads.history.size()
	check(not await ads._show("interstitial", "level_end", 9), "ads refuse without consent")
	check(ads.history.size() == before + 1 and ads.history.back().get("refused") == "consent"
			and ads.provider.shown.is_empty(), "no ad request was made")
	fake.answer = "obtained"
	check(await consent.open_privacy_options() and consent.state == "obtained"
			and fake.privacy_opened == 1, "privacy options update the answer")
	# Errors: a failed update keeps the last saved answer; a failed form refuses.
	fake.fail_update = true
	consent.gathered = false
	check(await consent.gather() and consent.last_error != "", "failed update keeps saved answer")
	consent.reset()
	check(not await consent.gather(), "failed update with nothing saved refuses")
	fake = Fakes.FakeConsent.new()
	fake.geography = "eea"
	fake.fail_form = true
	consent.provider = fake
	consent.reset()
	check(not await consent.gather() and consent.last_error == "fake form error", "form error refuses")
	consent.provider = Fakes.FakeConsent.new()
	consent.reset()

	analytics.level_start(3)
	analytics.level_end(3, true, 7)
	var last: Dictionary = analytics.provider.events.back()
	check(last.event == "level_end" and last.params.steps == 7, "analytics events")

	check(iap.products.has("remove_ads"), "products from monetization.json")
	check(not await iap.buy("nope"), "unknown product refused")
	iap.provider.fail_next = true
	check(not await iap.buy("remove_ads") and not iap.is_payer(), "failed purchase changes nothing")
	var got := []
	iap.purchased.connect(func(id): got.append(id))
	check(await iap.buy("remove_ads") and iap.owns("remove_ads") and iap.is_payer(), "purchase owned")
	check(await iap.restore() == ["remove_ads"] and got == ["remove_ads", "remove_ads"], "restore")
	save.data.purchases = {"owned": {}, "payer": false}

	var host := Control.new()
	root.add_child(host)
	var rewards := []
	var popup: Control = ads.offer_rewarded(host, "hint", func(): rewards.append(1))
	popup.find_children("*", "Button", true, false)[1].pressed.emit()
	await process_frame
	check(rewards.is_empty(), "declined offer gives nothing")
	popup = ads.offer_rewarded(host, "hint", func(): rewards.append(1))
	popup.find_children("*", "Button", true, false)[0].pressed.emit()
	for i in 4:
		await process_frame
	check(rewards == [1] and consent.state == "not_required", "accepted offer rewards once after consent")
	ads.provider.fail_next = true
	popup = ads.offer_rewarded(host, "hint", func(): rewards.append(1))
	popup.find_children("*", "Button", true, false)[0].pressed.emit()
	for i in 4:
		await process_frame
	check(rewards == [1], "failed video gives no reward")
	check(ads.offer_rewarded(host, "free_coins", func(): pass) == null, "unconfigured placement")

	var now := [0.0]
	ads.clock = func() -> float: return now[0]
	check(ads.interstitial_block(4) == "before first_level", "no interstitial before level 5")
	check(ads.interstitial_block(5) == "first minutes", "quiet first minutes")
	now[0] = 400.0
	check(await ads.on_level_end(5), "interstitial at level 5")
	check(ads.interstitial_block(6) == "too soon", "spacing")
	save.data.purchases.payer = true
	check(ads.interstitial_block(20) == "payer", "payers see none")
	host.queue_free()

	if failures.is_empty():
		print("KIT MONEY PASS")
	else:
		for f in failures:
			printerr("KIT MONEY FAIL: " + f)
	quit(0 if failures.is_empty() else 1)
