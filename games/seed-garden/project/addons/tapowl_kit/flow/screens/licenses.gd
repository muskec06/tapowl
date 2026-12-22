# SPDX-License-Identifier: AGPL-3.0-or-later
# Third-party notices of everything the app ships: kit/legal/notices.json (font, Android
# plugins; only the entries present in this build) and the engine's own list. The texts
# stay in their original language. One label per paragraph, so off-screen text costs
# no drawing.
extends Control

const NOTICES := "res://addons/tapowl_kit/legal/notices.json"


func _ready() -> void:
	var box: VBoxContainer = UI.screen_root(self)
	box.add_child(UI.label(tr("KIT_LICENSES"), "title"))
	var scroll := ScrollContainer.new()
	scroll.name = "Scroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	for entry in entries():
		list.add_child(_text(entry[0], false))
		for part in str(entry[1]).split("\n\n", false):
			list.add_child(_text(part, true))
	box.add_child(UI.button(tr("KIT_BACK"), func(): Flow.back()))


## [[title, text], ...] for this build.
static func entries() -> Array:
	var out := []
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(NOTICES))
	for n in data.notices:
		if n.has("singleton") and not Engine.has_singleton(n.singleton):
			continue
		if n.has("feature") and not OS.has_feature(n.feature):
			continue
		out.append(["%s (%s)" % [n.name, n.license], n.text])
	out.append(["Godot Engine (MIT)", Engine.get_license_text()])
	for c in Engine.get_copyright_info():
		var lines := []
		for part in c.parts:
			for holder in part.copyright:
				lines.append("© " + holder)
			lines.append("License: " + part.license)
		out.append([c.name, "\n".join(lines)])
	var texts := Engine.get_license_info()
	for id in texts:
		out.append([id, texts[id]])
	return out


func _text(text: String, muted: bool) -> Label:
	var l: Label = UI.label(text, "small" if muted else "body", muted)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	return l
