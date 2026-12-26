class_name SettingsWork
extends Node
## Makes the settings do their thing: hears GameSettings.changed and hands each value to whoever owns that part of the screen.
## Made by slice.gd; the Settings page (settings_page.gd) finds it as `settings.work` for what isn't a plain value: the zoom, a sample
## of a sound, the FPS report, waiting for a key. A new setting: a line in _apply().
## Read by their owners themselves: the spell buttons' settings (screen/bar), fps, fxRows and minimap (screen/frames, hud_windows.gd). The ones the
## rules must know (GameSettings.FOR_RULES) go in through input_router.gd.

const PHONE := ["mobile", "web_android", "web_ios"]
const SLIDERS := {&"sfxVol": "You", &"mobVol": "Monsters", &"ambVol": "Ambience", &"talkVol": "Talk", &"musVol": "Music"}

var settings: GameSettings
var zoom: ViewZoom
var perf: PerfReport
var hud: Control
var router: Node
var sound: SoundBoard
var names := TargetName.new()
var stick := DragStick.new()
var more := false                         # "More settings" folded out
var pc := not PHONE.any(func(f: String) -> bool: return OS.has_feature(f))     # a keyboard and a mouse
var note := ""                            # what the keys' rows last said
var zoom_seg: UiSeg                       # the open page's zoom row, so a pinch moves it too
var zoom_bar: UiSlider
var _wait_list := &""                     # the row waiting for a key: which list, which place
var _wait_row := -1
var _page: Control                        # something on the page as it was last written: gone = he left the page
var _window: UiWindow


## slice: slice.gd, once everything it owns is set up.
func setup(slice: Node) -> void:
	settings = slice.settings
	zoom = slice.zoom
	perf = slice.perf
	hud = slice.hud
	router = slice.router
	sound = slice.sound
	settings.work = self
	slice.pops.add_child(names)
	names.setup(slice.state, slice.actors, hud)
	slice.cast_bars.names = names
	hud.add_child(stick)
	hud.move_child(stick, 0)                  # under everything you can press
	stick.setup(router, hud)
	var p: PlayerModel = slice.state.player(slice.me)
	if p and p.horse.own and not p.horse.auto and not slice.keeper.data.settings.has("autoMount"):
		settings.put(&"autoMount", false)         # chosen at the stable before this was a setting
	settings.changed.connect(_apply)
	zoom.settled.connect(func(_s: int) -> void: _show_zoom())
	hud.map.pins_sized.connect(func(to: String) -> void: settings.put(&"pins", to))
	for key: StringName in [&"sound", &"music", &"pins", &"mobNames", &"move", &"showJoy", &"left"] + SLIDERS.keys():
		_apply(key)


func _apply(key: StringName) -> void:
	var v: Variant = settings.at(key)
	match key:
		&"sound", &"allVol":
			sound.set_level("Master", settings.at(&"allVol") / 100.0 if settings.at(&"sound") else 0.0)
		&"music":
			sound.music.allow(v)
		&"sfxVol", &"mobVol", &"ambVol", &"talkVol", &"musVol":
			sound.set_level(SLIDERS[key], v / 100.0)
		&"pins":
			hud.set_pins(v)
		&"mobNames":
			names.on = v
		&"move":
			router.move = v
			stick.on = v == "joy" and settings.at(&"showJoy")
		&"showJoy":
			stick.on = v and settings.at(&"move") == "joy"
		&"left":
			hud.chat.layout(hud.size, v)


## A slider was let go: what that kind sounds like now.
func sample(key: StringName) -> void:
	match key:
		&"musVol":
			sound.music.hear()
		&"mobVol":
			sound.voices.at_you("notice_wolf")
		&"talkVol":
			sound.talk.heard(&"talk_line", {"kind": &"digger", "act": false, "text": "A line to hear"})
		&"ambVol":
			sound.ambience.critter("crow", sound.voices.ear + Vector2(20, 0))
		_:
			sound.voices.at_you("hit_blade")


func _show_zoom() -> void:
	if is_instance_valid(zoom_seg) and is_instance_valid(zoom_bar):
		zoom_seg.turn_on(zoom.want())
		zoom_bar.set_value(zoom.want())


# ---------- The page ----------

## The page is being written; c = something on it. He went elsewhere in between: folded again, no row waits for a key.
func page_written(window: UiWindow, c: Control) -> void:
	_page = c
	_window = window


func page_begins() -> void:
	if not is_instance_valid(_page):
		more = false
		note = ""
		_wait_row = -1


## Waits for a key for this row; the same row again: no longer.
func wait_for(which: StringName, i: int) -> void:
	if waits(which, i):
		_wait_row = -1
		note = "No change."
	else:
		_wait_list = which
		_wait_row = i
		note = "Press a key for %s (hold Shift or Alt for a combo). Esc cancels." % KeyBinds.row_name(which, i)


func waits(which: StringName, i: int) -> bool:
	return _wait_row == i and _wait_list == which


## A key went down. True: it was the answer to a waiting row, not a spell (input_router.gd asks first).
func takes_key(e: InputEventKey) -> bool:
	if _wait_row < 0:
		return false
	if not is_instance_valid(_page) or not _page.is_visible_in_tree():
		_wait_row = -1
		return false
	var b := KeyBinds.of(e)
	if b.key in KeyBinds.ALONE:
		return true
	if b.key == KEY_ESCAPE:
		note = "No change."
		_wait_row = -1
	elif KeyBinds.TAKEN.has(b.key):
		note = "%s is used for %s. Pick another key (Esc to cancel)." % [OS.get_keycode_string(b.key), KeyBinds.TAKEN[b.key]]
	else:
		note = KeyBinds.bind(settings, _wait_list, _wait_row, b)
		_wait_row = -1
	_window.stale()
	return true
