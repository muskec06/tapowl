# SPDX-License-Identifier: AGPL-3.0-or-later
# I18n (autoload): kit translations, locale choice and switching, plurals, numbers.
# Kit keys start with KIT_ so they never collide with game keys.
extends Node

signal locale_changed(locale: String)

const KIT_DIR := "res://addons/tapowl_kit/i18n/"
const FALLBACK := "en"
const SEPARATORS := {"en": [",", "."], "tr": [".", ","]}


func _ready() -> void:
	for file in DirAccess.get_files_at(KIT_DIR):
		if file.ends_with(".po"):
			var t: Translation = load(KIT_DIR + file)
			if t != null:
				TranslationServer.add_translation(t)
	TranslationServer.set_locale(initial_locale())


func locales() -> Array:
	var result := []
	for loc in TranslationServer.get_loaded_locales():
		if not result.has(loc):
			result.append(loc)
	result.sort()
	return result


## Saved locale, else the OS language when supported, else English.
func initial_locale() -> String:
	var save := get_node_or_null("/root/Save")
	var saved: String = str(save.setting("locale")) if save != null else ""
	if saved != "" and locales().has(saved):
		return saved
	var os_lang := OS.get_locale_language()
	return os_lang if locales().has(os_lang) else FALLBACK


func locale() -> String:
	return TranslationServer.get_locale().substr(0, 2)


## Switches language, saves it and re-shows the current screen.
func set_locale(loc: String) -> void:
	if not locales().has(loc):
		push_warning("i18n: unsupported locale %s" % loc)
		return
	TranslationServer.set_locale(loc)
	var save := get_node_or_null("/root/Save")
	if save != null:
		save.set_setting("locale", loc)
	locale_changed.emit(loc)
	var flow := get_node_or_null("/root/Flow")
	if flow != null and flow.current != "":
		flow.reload()


func next_locale() -> String:
	var all := locales()
	return all[(all.find(locale()) + 1) % all.size()] if not all.is_empty() else FALLBACK


## tr(key + "_ONE" | "_OTHER") with {n} replaced by the formatted number.
func plural(key: String, n: int) -> String:
	var form := "_ONE" if n == 1 else "_OTHER"
	return tr(key + form).format({"n": number(n)})


func number(n: int) -> String:
	var seps: Array = SEPARATORS.get(locale(), SEPARATORS.en)
	var digits := str(absi(n))
	var out := ""
	while digits.length() > 3:
		out = seps[0] + digits.right(3) + out
		digits = digits.left(digits.length() - 3)
	return ("-" if n < 0 else "") + digits + out
