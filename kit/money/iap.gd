# SPDX-License-Identifier: AGPL-3.0-or-later
# Iap (autoload): products from res://monetization.json, buy, restore, ownership.
# Non-consumables are kept in Save; consumables only emit `purchased` for the game.
extends Node

signal purchased(product_id: String)

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")
const CONFIG := "res://monetization.json"

var provider: Object = Fakes.FakeIap.new()
var products := {}


func _ready() -> void:
	products = {}
	for p in _config().get("products", []):
		products[p.id] = p


func product(product_id: String) -> Dictionary:
	return products.get(product_id, {})


func owns(product_id: String) -> bool:
	return _purchases().owned.has(product_id)


## True once the player has bought anything (payers never see interstitials).
func is_payer() -> bool:
	return bool(_purchases().payer)


func buy(product_id: String) -> bool:
	if not products.has(product_id):
		push_warning("iap: unknown product %s" % product_id)
		return false
	var ok: bool = await provider.buy(product_id, get_tree())
	if ok:
		var p := _purchases()
		p.payer = true
		if products[product_id].type == "non_consumable":
			p.owned[product_id] = true
		_save()
		if has_node("/root/Analytics"):
			get_node("/root/Analytics").event("purchase", {"product": product_id})
		purchased.emit(product_id)
	return ok


func restore() -> Array:
	var restored: Array = await provider.restore(_purchases().owned.keys(), get_tree())
	for id in restored:
		purchased.emit(id)
	return restored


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
