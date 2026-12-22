# SPDX-License-Identifier: AGPL-3.0-or-later
# Iap provider over Google Play Billing, reached through the Android singleton of the
# pinned billing plugin (tools/plugins.json). It uses no plugin script, so the kit parses
# in games without the plugin; create() returns null there. Same methods as FakeIap.
# One-time products only (non-consumables are acknowledged; consumables are Phase 8).
extends RefCounted

const SINGLETON := "GodotGooglePlayBilling"
const TIMEOUT := 15.0
const FLOW_TIMEOUT := 600.0  # the player is in Google's purchase sheet
# BillingClient.BillingResponseCode / PurchaseState of the plugin.
const OK := 0
const USER_CANCELED := 1
const ITEM_ALREADY_OWNED := 7
const PURCHASED := 1
const PENDING := 2

var name := "play"
var product_ids: Array = []
var _plugin: Object
var _connected := false
var _details := {}  # product id -> product details dictionary


static func create(ids: Array) -> Object:
	if not Engine.has_singleton(SINGLETON):
		return null
	var p = new()
	p.product_ids = ids.duplicate()
	p._plugin = Engine.get_singleton(SINGLETON)
	p._plugin.initPlugin()
	return p


func buy(product_id: String, tree: SceneTree) -> String:
	if not await _ready_for(tree, [product_id]):
		return "error"
	var box := {"done": false, "result": {}}
	var updated := func(result: Dictionary):
		box.result = result
		box.done = true
	var sig := Signal(_plugin, "on_purchase_updated")
	sig.connect(updated)
	var started: Dictionary = _plugin.purchase(product_id, "", "", false)
	var code := int(started.get("response_code", OK))
	if code != OK:
		sig.disconnect(updated)
		return "owned" if code == ITEM_ALREADY_OWNED else "error"
	await _wait(tree, box, FLOW_TIMEOUT)
	sig.disconnect(updated)
	if not box.done:
		return "error"
	code = int(box.result.get("response_code", -99))
	if code == USER_CANCELED:
		return "cancelled"
	if code == ITEM_ALREADY_OWNED:
		return "owned"
	if code != OK:
		return "error"
	for purchase in box.result.get("purchases", []):
		if not Array(purchase.get("product_ids", [])).has(product_id):
			continue
		if int(purchase.get("purchase_state", 0)) == PENDING:
			return "pending"
		if int(purchase.get("purchase_state", 0)) == PURCHASED:
			await _acknowledge(purchase, tree)
			return "purchased"
	return "error"


## Product ids the player owns according to Play (acknowledges any that are not yet).
func restore(owned: Array, tree: SceneTree) -> Array:
	if not await _connect(tree):
		return owned.duplicate()
	var box := {"done": false, "result": {}}
	var answered := func(result: Dictionary):
		box.result = result
		box.done = true
	var sig := Signal(_plugin, "query_purchases_response")
	sig.connect(answered, CONNECT_ONE_SHOT)
	_plugin.queryPurchases("inapp", false)
	await _wait(tree, box)
	if sig.is_connected(answered):
		sig.disconnect(answered)
	if not box.done or int(box.result.get("response_code", -99)) != OK:
		return owned.duplicate()  # offline: keep what the save says
	var out := []
	for purchase in box.result.get("purchases", []):
		if int(purchase.get("purchase_state", 0)) != PURCHASED:
			continue
		await _acknowledge(purchase, tree)
		for id in purchase.get("product_ids", []):
			if not out.has(str(id)):
				out.append(str(id))
	return out


## Asks Play for the products' details, so price() knows the localized prices.
func load_prices(tree: SceneTree) -> void:
	await _ready_for(tree, product_ids)


## Localized price from Play ("" until the product details arrived).
func price(product_id: String) -> String:
	var offers = _details.get(product_id, {}).get("one_time_purchase_offer_details_list")
	if offers is Array and not offers.is_empty():
		return str(offers[0].get("formatted_price", ""))
	return ""


func _ready_for(tree: SceneTree, ids: Array) -> bool:
	if not await _connect(tree):
		return false
	var missing := ids.filter(func(id): return not _details.has(id))
	if missing.is_empty():
		return true
	var box := {"done": false, "result": {}}
	var answered := func(result: Dictionary):
		box.result = result
		box.done = true
	var sig := Signal(_plugin, "query_product_details_response")
	sig.connect(answered, CONNECT_ONE_SHOT)
	var query := PackedStringArray(product_ids)
	for id in ids:
		if not query.has(id):
			query.append(id)
	_plugin.queryProductDetails(query, "inapp")
	await _wait(tree, box)
	if sig.is_connected(answered):
		sig.disconnect(answered)
	if box.done and int(box.result.get("response_code", -99)) == OK:
		for d in box.result.get("product_details", []):
			_details[str(d.get("product_id", ""))] = d
	return ids.all(func(id): return _details.has(id))


func _connect(tree: SceneTree) -> bool:
	if _connected and bool(_plugin.isReady()):
		return true
	var box := {"done": false, "ok": false}
	var ok_cb := func():
		box.ok = true
		box.done = true
	var fail_cb := func(_code: int, _message: String): box.done = true
	Signal(_plugin, "connected").connect(ok_cb, CONNECT_ONE_SHOT)
	Signal(_plugin, "connect_error").connect(fail_cb, CONNECT_ONE_SHOT)
	_plugin.startConnection()
	await _wait(tree, box)
	for pair in [["connected", ok_cb], ["connect_error", fail_cb]]:
		var sig := Signal(_plugin, pair[0])
		if sig.is_connected(pair[1]):
			sig.disconnect(pair[1])
	_connected = box.ok
	return box.ok


func _acknowledge(purchase: Dictionary, tree: SceneTree) -> void:
	if bool(purchase.get("is_acknowledged", false)):
		return
	var box := {"done": false}
	var token := str(purchase.get("purchase_token", ""))
	var answered := func(result: Dictionary):
		if str(result.get("token", "")) == token:
			box.done = true
	var sig := Signal(_plugin, "acknowledge_purchase_response")
	sig.connect(answered)
	_plugin.acknowledgePurchase(token)
	await _wait(tree, box)
	sig.disconnect(answered)


func _wait(tree: SceneTree, box: Dictionary, limit := TIMEOUT) -> void:
	var start := Time.get_ticks_msec()
	while not box.done and Time.get_ticks_msec() - start < limit * 1000.0:
		await tree.process_frame
