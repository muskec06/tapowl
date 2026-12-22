# SPDX-License-Identifier: AGPL-3.0-or-later
# Default settings screen (a template may provide its own res://scenes/settings.tscn).
extends Control

var _buy: Button


func _ready() -> void:
	var box: VBoxContainer = UI.screen_root(self)
	box.add_child(UI.label(tr("KIT_SETTINGS"), "title"))
	_toggle(box, "KIT_SOUND", func(): return Audio.sound_enabled(),
			func(on): Audio.set_sound_enabled(on))
	_toggle(box, "KIT_MUSIC", func(): return Audio.music_enabled(),
			func(on): Audio.set_music_enabled(on))
	_toggle(box, "KIT_HAPTICS", func(): return bool(Save.setting("haptics")),
			func(on): Save.set_setting("haptics", on))
	var motion := UI.button("")
	motion.pressed.connect(func():
		Save.set_setting("reduce_motion", not bool(Save.setting("reduce_motion")))
		_motion_text(motion))
	_motion_text(motion)
	box.add_child(motion)
	var lang := UI.button(tr("KIT_LANGUAGE") % tr("KIT_LANG_NAME"),
			func(): I18n.set_locale(I18n.next_locale()))
	box.add_child(lang)
	_purchases(box)
	if has_node("/root/Consent") and get_node("/root/Consent").privacy_options_required():
		var privacy := UI.button(tr("KIT_PRIVACY_OPTIONS"),
				func(): get_node("/root/Consent").open_privacy_options())
		privacy.name = "PrivacyOptions"
		box.add_child(privacy)
	var legal := UI.button(tr("KIT_LICENSES"), func(): Flow.goto("licenses"))
	legal.name = "Licenses"
	box.add_child(legal)
	box.add_child(UI.button(tr("KIT_BACK"), func(): Flow.back()))


func _toggle(box: Container, key: String, get_on: Callable, set_on: Callable) -> void:
	var b := UI.button("")
	var refresh := func(): b.text = tr(key + ("_ON" if get_on.call() else "_OFF"))
	b.pressed.connect(func():
		set_on.call(not get_on.call())
		refresh.call())
	refresh.call()
	box.add_child(b)


func _motion_text(b: Button) -> void:
	b.text = tr("KIT_MOTION_REDUCED" if Save.setting("reduce_motion") else "KIT_MOTION_FULL")


## "Remove ads" (while not owned) and "Restore purchases", when a store is available.
func _purchases(box: Container) -> void:
	if not has_node("/root/Iap"):
		return
	var iap: Node = get_node("/root/Iap")
	if not iap.store_available() or not iap.products.has("remove_ads"):
		return
	if iap.owns("remove_ads"):
		box.add_child(UI.label(tr("KIT_ADS_REMOVED"), "body"))
	else:
		var buy := UI.button("")
		_buy = buy
		_price_text()
		iap.prices_changed.connect(_price_text)
		if iap.price_text("remove_ads") == "":
			iap.load_prices()
		buy.name = "RemoveAds"
		buy.pressed.connect(func():
			buy.disabled = true
			var ok: bool = await iap.buy("remove_ads")
			if ok:
				UI.toast(self, tr("KIT_ADS_REMOVED"), 1.5)
				buy.text = tr("KIT_ADS_REMOVED")
			else:
				buy.disabled = false
				if iap.last_result == "pending":
					UI.toast(self, tr("KIT_PURCHASE_PENDING"), 1.5)
				elif iap.last_result != "cancelled":
					UI.toast(self, tr("KIT_PURCHASE_FAILED"), 1.5))
		box.add_child(buy)
	var restore := UI.button(tr("KIT_RESTORE_PURCHASES"))
	restore.name = "RestorePurchases"
	restore.pressed.connect(func():
		await iap.restore()
		UI.toast(self, tr("KIT_RESTORED"), 1.5))
	box.add_child(restore)


## The price joins the button once the store has answered.
func _price_text() -> void:
	var iap: Node = get_node("/root/Iap")
	if iap.owns("remove_ads"):
		return
	var price: String = iap.price_text("remove_ads")
	_buy.text = tr("KIT_REMOVE_ADS_PLAIN") if price == "" else tr("KIT_REMOVE_ADS") % price
