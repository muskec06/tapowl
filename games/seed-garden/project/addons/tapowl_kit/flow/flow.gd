# SPDX-License-Identifier: AGPL-3.0-or-later
# Flow (autoload): screen changes with a fade, history for back, pause overlay, and the
# Android back button (menu, age: quit; paused: resume; level/result: menu; others: back).
# Screens are scenes the template provides at res://scenes/<name>.tscn:
# menu, level, result (required) and pause (optional). The kit supplies defaults in
# res://addons/tapowl_kit/flow/screens/ (settings) when the template has none.
# A screen reads Flow.params in its _ready().
extends CanvasLayer

signal screen_changed(screen: String)

const SCREENS_DIR := "res://scenes/"
const KIT_SCREENS_DIR := "res://addons/tapowl_kit/flow/screens/"

var fade_time := 0.2
var params := {}
var current := ""
var history: Array[String] = []
var busy := false
## Gates set dry_run to record navigation instead of performing it (see bridge/ui_dump.gd).
var dry_run := false
var requests: Array = []
var _curtain := ColorRect.new()
var _pause_layer: CanvasLayer


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_curtain.color = Color(0, 0, 0, 0)
	_curtain.set_anchors_preset(Control.PRESET_FULL_RECT)
	_curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_curtain)
	get_tree().quit_on_go_back = false  # Android back goes through go_back()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST:
		go_back()


## What the Android back button does now: "quit", "resume", "menu", "back" or "" (busy).
func back_action() -> String:
	if busy:
		return ""
	if is_paused():
		return "resume"
	if current == "" or current == "menu" or current == "age":
		return "quit"
	if current == "level" or current == "result" or history.size() < 2:
		return "menu"
	return "back"


func go_back() -> void:
	var action := back_action()
	print("TAPOWL back %s" % action)  # read by the emulator smoke test
	match action:
		"quit":
			get_tree().quit()
		"resume":
			pause(false)
		"menu":
			goto("menu")
		"back":
			back()


func screen_path(screen: String) -> String:
	var own := SCREENS_DIR + screen + ".tscn"
	var kit := KIT_SCREENS_DIR + screen + ".tscn"
	return kit if not ResourceLoader.exists(own) and ResourceLoader.exists(kit) else own


func has_screen(screen: String) -> bool:
	return ResourceLoader.exists(screen_path(screen))


## Fade out, change to the screen, fade in. Returns false if busy or missing.
func goto(screen: String, screen_params := {}) -> bool:
	if dry_run:
		requests.append({"screen": screen, "params": screen_params})
		return false
	if busy:
		return false
	if not has_screen(screen):
		push_error("flow: no screen %s" % screen_path(screen))
		return false
	busy = true
	params = screen_params
	await _fade(1.0)
	if get_tree().paused:
		pause(false)
	get_tree().change_scene_to_file(screen_path(screen))
	await get_tree().process_frame
	await get_tree().process_frame
	current = screen
	if history.is_empty() or history.back() != screen:
		history.append(screen)
	if OS.has_feature("editor"):
		print("FLOW %s" % screen)  # headless gates check that screens are reached
	await _fade(0.0)
	busy = false
	screen_changed.emit(screen)
	return true


## Re-shows the current screen with the same params (e.g. after a language change).
func reload() -> bool:
	if current == "":
		return false
	return await goto(current, params)


## Go to the previous screen in history; false when there is none.
func back() -> bool:
	if dry_run:
		requests.append({"screen": "<back>", "params": {}})
		return false
	if history.size() < 2:
		return false
	history.pop_back()
	var previous: String = history.pop_back()
	return await goto(previous)


func pause(on: bool) -> void:
	get_tree().paused = on
	if on and _pause_layer == null and has_screen("pause"):
		_pause_layer = CanvasLayer.new()
		_pause_layer.layer = 50
		_pause_layer.process_mode = Node.PROCESS_MODE_ALWAYS
		_pause_layer.add_child(load(screen_path("pause")).instantiate())
		get_tree().root.add_child(_pause_layer)
	elif not on and _pause_layer != null:
		_pause_layer.queue_free()
		_pause_layer = null


func is_paused() -> bool:
	return get_tree().paused


func _fade(alpha: float) -> void:
	_curtain.mouse_filter = Control.MOUSE_FILTER_STOP if alpha > 0 else Control.MOUSE_FILTER_IGNORE
	if fade_time <= 0:
		_curtain.color.a = alpha
		return
	var tween := create_tween()
	tween.tween_property(_curtain, "color:a", alpha, fade_time)
	await tween.finished
