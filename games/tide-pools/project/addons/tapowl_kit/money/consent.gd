# SPDX-License-Identifier: AGPL-3.0-or-later
# Consent (autoload): GDPR/UMP-style consent before any ad request. Saved in Save.
extends Node

const Fakes := preload("res://addons/tapowl_kit/money/fake_providers.gd")

var provider: Object = Fakes.FakeConsent.new()


## "unknown", "granted" or "denied".
func status() -> String:
	var save := get_node_or_null("/root/Save")
	return str(save.data.get("consent", "unknown")) if save != null else "unknown"


## Asks once (provider UI); returns the stored answer.
func request() -> String:
	if status() != "unknown":
		return status()
	var answer: String = await provider.request(get_tree())
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.data["consent"] = answer
		save.save_data()
	return answer


func personalized() -> bool:
	return status() == "granted"
