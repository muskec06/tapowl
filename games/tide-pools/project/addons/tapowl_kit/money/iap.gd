# SPDX-License-Identifier: AGPL-3.0-or-later
# Iap (autoload): products from res://monetization.json, buy, restore, ownership.
# Non-consumables are kept in Save; consumables only emit `purchased` for the game.
# Provider: Google Play Billing when the plugin's Android singleton exists (store
# candidates, D-054), else the scripted fake. With Play, purchases are restored at start.
extends Node

signal purchased(product_id: String)
## A purchase waits for payment (Play "pending"); it is granted by a later restore.
signal pending(product_id: String)
## Store prices arrived; read them with price_text().
signal prices_changed

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")
const Play := preload("res://addons/tapowl_kit/money/play_billing_provider.gd")
const CONFIG := "res://monetization.json"
const RESULTS := ["purchased", "pending", "cancelled", "owned", "error"]

var provider: Object = null
var products := {}
## Result of the last buy(): one of RESULTS.
var last_result := ""


func _ready() -> void:
	products = {}
	for p in _config().get("products", []):
		products[p.id] = p
	provider = Play.create(products.keys())
	if provider == null:
		provider = Fakes.FakeIap.new()
	else:
		_start_store.call_deferred()


func _start_store() -> void:
	await restore()
	await load_prices()


func product(product_id: String) -> Dictionary:
	return products.get(product_id, {})


func owns(product_id: String) -> bool:
	return _purchases().owned.has(product_id)


## True once the player has bought anything (payers never see interstitials).
func is_payer() -> bool:
	return bool(_purchases().payer)


## True when purchases can be offered: a real store, or the fake one in the editor
## (tests, bots). Web demos and other builds offer none (D-051).
func store_available() -> bool:
	return provider.name != "fake" or OS.has_feature("editor")


## Asks the store for localized prices (at start; settings asks again when one is missing).
func load_prices() -> void:
	await provider.load_prices(get_tree())
	prices_changed.emit()


## Localized price from the store; "" while a real store has not answered (never a wrong
## currency). The fake store shows the game.json USD price.
func price_text(product_id: String) -> String:
	var text: String = provider.price(product_id)
	if text == "" and provider.name == "fake" and products.has(product_id):
		text = "$%.2f" % float(products[product_id].get("price_usd", 0.0))
	return text


## Buys a product; true when the player owns it now (bought, or already owned).
func buy(product_id: String) -> bool:
	if not products.has(product_id):
		push_warning("iap: unknown product %s" % product_id)
		last_result = "error"
		return false
	var result: String = await provider.buy(product_id, get_tree())
	last_result = result if result in RESULTS else "error"
	if last_result == "pending":
		pending.emit(product_id)
	if last_result != "purchased" and last_result != "owned":
		return false
	_grant(product_id)
	if last_result == "purchased" and has_node("/root/Analytics"):
		get_node("/root/Analytics").event("purchase", {"product": product_id})
	purchased.emit(product_id)
	return true


## Asks the store which non-consumables the player owns and grants them.
func restore() -> Array:
	var restored: Array = await provider.restore(_purchases().owned.keys(), get_tree())
	for id in restored:
		if products.has(id) and products[id].type == "non_consumable":
			_grant(id)
			purchased.emit(id)
	return restored


func _grant(product_id: String) -> void:
	var p := _purchases()
	p.payer = true
	if products.has(product_id) and products[product_id].type == "non_consumable":
		p.owned[product_id] = true
	_save()


func _purchases() -> Dictionary:
	var save := get_node_or_null("/root/Save")
	if save == null:
		return {"owned": {}, "payer": false}
	return save.data.purchases


func _save() -> void:
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.save_data()


func _config() -> Dictionary:
	if not FileAccess.file_exists(CONFIG):
		return {}
	var json := JSON.new()
	return json.data if json.parse(FileAccess.get_file_as_string(CONFIG)) == OK else {}
