# SPDX-License-Identifier: AGPL-3.0-or-later
# Kit money test (ads, iap, analytics, consent with fake providers):
# godot --headless --path <game project> --script res://addons/tapowl_kit/tests/test_money.gd
extends SceneTree

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")
const Admob := preload("res://addons/tapowl_kit/money/admob_provider.gd")
const Play := preload("res://addons/tapowl_kit/money/play_billing_provider.gd")


## Scripted stand-in for the Play Billing plugin's Android singleton (same signals).
class MockBilling:
	extends Object
	signal connected
	signal connect_error(code: int, message: String)
	signal query_product_details_response(result: Dictionary)
	signal query_purchases_response(result: Dictionary)
	signal on_purchase_updated(result: Dictionary)
	signal acknowledge_purchase_response(result: Dictionary)
	var next_purchase := {"response_code": 0, "state": 1}
	var owned: Array = []
	var acked: Array = []
	var ready := false

	func initPlugin() -> void:
		pass

	func isReady() -> bool:
		return ready

	func startConnection() -> void:
		ready = true
		connected.emit.call_deferred()

	func queryProductDetails(ids: PackedStringArray, _type: String) -> void:
		var details := []
		for id in ids:
			details.append({"product_id": id, "one_time_purchase_offer_details_list":
					[{"formatted_price": "€2,99"}]})
		query_product_details_response.emit.call_deferred(
				{"response_code": 0, "product_details": details})

	func purchase(id: String, _a: String, _b: String, _c: bool) -> Dictionary:
		var code: int = next_purchase.response_code
		var result := {"response_code": code}
		if code == 0:
			result["purchases"] = [{"product_ids": [id], "purchase_state": next_purchase.state,
					"purchase_token": "t-" + id, "is_acknowledged": false}]
		on_purchase_updated.emit.call_deferred(result)
		return {"response_code": 0}

	func queryPurchases(_type: String, _subs: bool) -> void:
		var purchases := []
		for id in owned:
			purchases.append({"product_ids": [id], "purchase_state": 1,
					"purchase_token": "t-" + id, "is_acknowledged": acked.has("t-" + id)})
		query_purchases_response.emit.call_deferred({"response_code": 0, "purchases": purchases})

	func acknowledgePurchase(token: String) -> void:
		acked.append(token)
		acknowledge_purchase_response.emit.call_deferred({"response_code": 0, "token": token})


## Scripted stand-in for the AdMob plugin's Android singletons (same signal names).
class MockCore:
	extends Object
	signal on_initialization_complete(status: Dictionary)
	var log: Array = []
	func set_request_configuration(config: Dictionary, devices: Array) -> void:
		log.append(["config", config, devices])
	func initialize() -> void:
		log.append(["initialize"])
		on_initialization_complete.emit.call_deferred({})


class MockFormat:
	extends Object
	signal on_rewarded_ad_loaded(uid: int)
	signal on_rewarded_ad_failed_to_load(uid: int, err: Dictionary)
	signal on_rewarded_ad_dismissed_full_screen_content(uid: int)
	signal on_rewarded_ad_failed_to_show_full_screen_content(uid: int, err: Dictionary)
	signal on_rewarded_ad_user_earned_reward(uid: int, item: Dictionary)
	signal on_interstitial_ad_loaded(uid: int)
	signal on_interstitial_ad_failed_to_load(uid: int, err: Dictionary)
	signal on_interstitial_ad_dismissed_full_screen_content(uid: int)
	signal on_interstitial_ad_failed_to_show_full_screen_content(uid: int, err: Dictionary)
	var kind := ""
	var next := 0
	var fail_load := false
	var earn := true
	var log: Array = []

	func create() -> int:
		next += 1
		return next

	func load(unit: String, request: Dictionary, _keywords: Array, uid: int) -> void:
		log.append(["load", unit, request.get("google_request_agent", "")])
		if fail_load:
			emit_signal.call_deferred("on_%s_ad_failed_to_load" % kind, uid, {"message": "no fill"})
		else:
			emit_signal.call_deferred("on_%s_ad_loaded" % kind, uid)

	func show(uid: int) -> void:
		log.append(["show", uid])
		if kind == "rewarded" and earn:
			emit_signal.call_deferred("on_rewarded_ad_user_earned_reward", uid, {})
		emit_signal.call_deferred("on_%s_ad_dismissed_full_screen_content" % kind, uid)

	func destroy(uid: int) -> void:
		log.append(["destroy", uid])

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
	# Real providers ask the age first; under 18 never sees a form.
	fake = Fakes.FakeConsent.new()
	fake.asks_age = true
	fake.geography = "eea"
	consent.provider = fake
	save.data.erase("age_group")
	consent.reset()
	check(consent.needs_age() and consent.is_under_age() and not await consent.gather()
			and not consent.gathered, "nothing is gathered before the age answer")
	consent.set_age("nonsense")
	check(consent.needs_age(), "unknown age values are refused")
	consent.set_age("under_18")
	check(not consent.needs_age() and not await consent.gather() and fake.under_age
			and fake.forms_shown == 0, "under 18: tagged, no form, no ads while UMP says required")
	check(Admob.request_configuration(true).tag_for_under_age_of_consent == 1
			and Admob.request_configuration(true).max_ad_content_rating == "PG", "under-age requests")
	consent.set_age("adult")
	check(await consent.gather() and not fake.under_age and fake.forms_shown == 1
			and save.data.age_group == "adult", "adults get the normal form")
	check(Admob.request_configuration(false).tag_for_under_age_of_consent == 0
			and Admob.request_configuration(false).max_ad_content_rating == "PG", "adult requests")
	save.data.erase("age_group")
	consent.provider = Fakes.FakeConsent.new()
	consent.reset()
	check(not consent.needs_age(), "fake builds do not ask the age")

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
	# Scripted store: pending, cancelled and already-owned purchases.
	iap.provider = Fakes.FakeIap.new()
	var waiting := []
	iap.pending.connect(func(id): waiting.append(id))
	iap.provider.queue = ["pending", "cancelled", "owned"]
	check(not await iap.buy("remove_ads") and iap.last_result == "pending" and waiting == ["remove_ads"]
			and not iap.owns("remove_ads"), "pending purchase grants nothing yet")
	check(not await iap.buy("remove_ads") and iap.last_result == "cancelled" and not iap.is_payer(),
			"cancelled purchase changes nothing")
	check(await iap.buy("remove_ads") and iap.last_result == "owned" and iap.owns("remove_ads"),
			"already-owned purchase is granted")
	save.data.purchases = {"owned": {}, "payer": false}
	iap.provider.store_owned = ["remove_ads"]
	check(await iap.restore() == ["remove_ads"] and iap.owns("remove_ads") and iap.is_payer(),
			"restore grants what the store reports (e.g. a pending purchase that completed)")
	check(iap.store_available() and iap.price_text("remove_ads") == "$2.99", "store and price")
	save.data.purchases = {"owned": {}, "payer": false}
	iap.provider = Fakes.FakeIap.new()
	await _play_provider()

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
	check(host.find_child("Toast", true, false) != null, "failed video tells the player")
	await _slow_ads(host)
	check(ads.offer_rewarded(host, "free_coins", func(): pass) == null, "unconfigured placement")

	var now := [0.0]
	ads.clock = func() -> float: return now[0]
	check(ads.interstitial_block(4) == "before first_level", "no interstitial before level 5")
	check(ads.interstitial_block(5) == "first minutes", "quiet first minutes")
	now[0] = 400.0
	ads.provider.loaded = false
	ads.provider.no_fill = true
	var frame: int = Engine.get_process_frames()
	var shown: int = ads.provider.shown.size()
	check(not await ads.on_level_end(5) and Engine.get_process_frames() == frame
			and ads.provider.shown.size() == shown, "a level end never waits for a missing ad")
	check(ads.interstitial_block(6) == "", "a skipped ad does not count as shown")
	ads.provider.no_fill = false
	ads.provider.load_frames = 1
	ads.preload_ads()
	for i in 3:
		await process_frame
	check(await ads.on_level_end(5), "interstitial at level 5")
	check(ads.interstitial_block(6) == "too soon", "spacing")
	save.data.purchases.payer = true
	check(ads.interstitial_block(20) == "payer", "payers see none")
	host.queue_free()
	await _admob_provider()

	if failures.is_empty():
		print("KIT MONEY PASS")
	else:
		for f in failures:
			printerr("KIT MONEY FAIL: " + f)
	quit(0 if failures.is_empty() else 1)


func _admob_provider() -> void:
	check(Admob.create() == null, "no AdMob provider without the plugin singletons")
	var p = Admob.new()
	var core := MockCore.new()
	var rewarded := MockFormat.new()
	rewarded.kind = "rewarded"
	var inter := MockFormat.new()
	inter.kind = "interstitial"
	p._core = core
	p._plugins = {"rewarded": rewarded, "interstitial": inter}
	p.units = Admob.TEST_UNITS.duplicate()
	root.get_node("Consent").provider.asks_age = true  # no answer: under age
	check(await p.show("rewarded", "hint", self), "admob rewarded earns the reward")
	root.get_node("Consent").provider.asks_age = false
	check(core.log == [["config", Admob.request_configuration(true), []], ["initialize"]],
			"the age treatment is set before the SDK starts")
	check(rewarded.log[0] == ["load", Admob.TEST_UNITS.rewarded, Admob.REQUEST_AGENT]
			and rewarded.log.has(["destroy", 1]), "admob loads the test unit and frees the ad")
	for i in 5:
		await process_frame
	check(p.is_ready("rewarded"), "admob preloads the next rewarded ad")
	p._loaded.rewarded.at -= Admob.MAX_AGE + 1.0
	check(not p.is_ready("rewarded") and rewarded.log.has(["destroy", 2]), "old ads are dropped")
	# Two callers while one ad loads share it.
	var loads: int = rewarded.log.filter(func(e): return e[0] == "load").size()
	p.prepare("rewarded", self)
	check(await p.prepare("rewarded", self), "prepare joins a running load")
	check(rewarded.log.filter(func(e): return e[0] == "load").size() == loads + 1, "one load only")
	rewarded.earn = false
	check(not await p.show("rewarded", "hint", self) and not p.show_failed,
			"closing early earns nothing and is not a failure")
	check(await p.show("interstitial", "level_end", self), "admob interstitial")
	inter.fail_load = true
	for i in 5:
		await process_frame
	p._loaded.erase("interstitial")
	check(not await p.show("interstitial", "level_end", self) and p.show_failed,
			"no fill shows nothing")
	check(inter.log.back()[0] == "destroy", "a failed load is freed")
	check(not await p.show("banner", "x", self), "unknown format refused")
	for o in [core, rewarded, inter]:
		o.free()


## A rewarded ad that is not loaded: wait popup, cancel, no fill, then success.
func _slow_ads(host: Control) -> void:
	var ads: Node = root.get_node("Ads")
	var rewards := []
	var offer := func() -> void:
		var popup: Control = ads.offer_rewarded(host, "hint", func(): rewards.append(1))
		popup.find_children("*", "Button", true, false)[0].pressed.emit()
	var shown: int = ads.provider.shown.size()
	ads.provider.loaded = false
	ads.provider.load_frames = 6
	offer.call()
	await process_frame
	var wait: Node = host.find_child("AdLoading", true, false)
	check(wait != null, "a loading ad shows a wait popup")
	wait.find_children("*", "Button", true, false)[0].pressed.emit()
	for i in 10:
		await process_frame
	check(rewards.is_empty() and ads.provider.shown.size() == shown
			and host.find_child("AdLoading", true, false) == null, "a cancelled offer shows no ad")
	ads.provider.loaded = false
	ads.provider.no_fill = true
	offer.call()
	for i in 10:
		await process_frame
	check(rewards.is_empty() and ads.provider.shown.size() == shown
			and host.find_child("AdLoading", true, false) == null, "no fill closes the wait popup")
	ads.provider.no_fill = false
	offer.call()
	for i in 14:
		await process_frame
	check(rewards == [1] and host.find_child("AdLoading", true, false) == null,
			"a slow ad still gives its reward")
	ads.provider.loaded = true


func _play_provider() -> void:
	check(Play.create(["remove_ads"]) == null, "no Play provider without the plugin singleton")
	var p = Play.new()
	var mock := MockBilling.new()
	p._plugin = mock
	p.product_ids = ["remove_ads"]
	var iap: Node = root.get_node("Iap")
	iap.provider = p
	check(iap.price_text("remove_ads") == "", "no USD price while Play has not answered")
	var told := []
	iap.prices_changed.connect(func(): told.append(1))
	await iap.load_prices()
	check(iap.price_text("remove_ads") == "€2,99" and told == [1], "Play price before any purchase")
	iap.provider = Fakes.FakeIap.new()
	check(await p.buy("remove_ads", self) == "purchased" and mock.acked == ["t-remove_ads"],
			"play purchase is acknowledged")
	check(p.price("remove_ads") == "€2,99", "play price from product details")
	mock.next_purchase = {"response_code": 0, "state": 2}
	check(await p.buy("remove_ads", self) == "pending", "play pending purchase")
	mock.next_purchase = {"response_code": 1, "state": 0}
	check(await p.buy("remove_ads", self) == "cancelled", "play cancelled purchase")
	mock.next_purchase = {"response_code": 7, "state": 0}
	check(await p.buy("remove_ads", self) == "owned", "play already owned")
	mock.owned = ["remove_ads", "other"]
	mock.acked = []
	check(await p.restore([], self) == ["remove_ads", "other"] and mock.acked.size() == 2,
			"play restore lists and acknowledges owned purchases")
	mock.free()
