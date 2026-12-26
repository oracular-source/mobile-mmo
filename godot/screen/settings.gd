class_name GameSettings
extends RefCounted
## Everything on the Settings page, one per phone (js/state.js settings, same names and defaults). The screen reads a value with
## `at(key)` and hears `changed(key)`; whoever owns a thing on screen applies it. Kept in the save's `settings`. The few the
## rules must know go in as Intent.option_value (input_router.gd), again whenever another character is played.

signal changed(key: StringName)

const DEFAULTS := {&"scheme": "grid", &"left": false, &"gridSize": "S", &"padSize": "M", &"flick": "normal", &"nextTgt": "pick",
	&"autoCast": true, &"autoRoot": true, &"mezPick": "target", &"move": "joy", &"showJoy": false, &"minimap": true, &"pins": "S",
	&"mobNames": true, &"fps": true, &"fxRows": 1, &"pickUp": "all", &"autoMount": true, &"sound": true, &"allVol": 70, &"sfxVol": 70,
	&"mobVol": 70, &"othVol": 70, &"ambVol": 80, &"talkVol": 70, &"musVol": 80, &"music": true, &"spellKeys": [], &"petKeys": [], &"uiSize": 100}     # no keys = the usual ones (settings/key_binds.gd)
const FOR_RULES: Array[StringName] = [&"nextTgt", &"autoCast", &"autoRoot", &"mezPick", &"pickUp", &"autoMount"]

var work: SettingsWork                    # who makes them do their thing (settings/settings_work.gd)
var _keeper: SaveKeeper


func _init(keeper: SaveKeeper) -> void:
	_keeper = keeper
	if keeper.data.settings.has("mute"):         # the Dev menu's switch, before there was a Settings page
		keeper.data.settings["sound"] = not bool(keeper.data.settings.mute)
		keeper.data.settings.erase("mute")


func at(key: StringName) -> Variant:
	var d: Variant = DEFAULTS.get(key)
	var v: Variant = _keeper.data.settings.get(String(key))
	if v == null or (typeof(v) != typeof(d) and not (d is int and v is float)):
		return d
	return int(v) if d is int else v


func put(key: StringName, v: Variant) -> void:
	if at(key) == v:
		return
	_keeper.set_setting(String(key), v)
	changed.emit(key)
