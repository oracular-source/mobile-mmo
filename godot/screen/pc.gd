class_name Pc
extends RefCounted
## The PC layout's one switch and its sizes (js/pc.js, css/pc.css, js/render.js uiScale; docs/area-rules.md "PC layout"). On for a
## mouse and keyboard with a window wider than it is tall; a phone, a tablet or an upright window keeps the phone's layout.
## hud.gd calls `update` before anything is laid out; every other file only reads `on` and the numbers here. All of them are page px,
## as on the phone: the page is just much wider, because the pieces keep their size instead of stretching with the window.

const PHONE := ["mobile", "web_android", "web_ios"]
const C := UiTheme.CSS
const EDGE := 15.0                       # to the screen's edges (web 8 px)
const MAP := Vector2(248, 248)           # the minimap (web 132 px)
const MENU_X := MAP.x + EDGE + 11.0      # Menu, Mount and Dev stand in a column this far from the right edge
const WIN_Y := EDGE + MAP.y + 26.0       # windows start under the minimap and the build id...
const WIN_FLOOR := 139.0                 # ...and end above the spell bar (web 74 px)
const TALK_W := 760.0
const NOTE_Y := 200.0                    # good drops, banners and questions, top middle
const LEAST := Vector2(900, 560)         # css px the layout needs; a smaller window makes everything smaller instead

static var on := false
static var _taps: Array = []
static var force := 0                    # tests: 1 = always, -1 = never


## A mouse to point with, and no finger. The browser knows; elsewhere the system's name has to do.
static func has_mouse() -> bool:
	if PHONE.any(func(f: String) -> bool: return OS.has_feature(f)):
		return false
	if OS.has_feature("web"):
		return bool(JavaScriptBridge.eval("matchMedia('(pointer: fine)').matches&&!matchMedia('(pointer: coarse)').matches", true))
	return true


## The game's words are a phone's; with a mouse you click. (Bone Tap and Twin Tap are a Necromancer's spells.)
static func words(t: String) -> String:
	if not on:
		return t
	if _taps.is_empty():
		for q: Array in [["(?<!Bone )(?<!Twin )\\bTap\\b", "Click"], ["\\btap\\b", "click"], ["\\btapped\\b", "clicked"]]:
			_taps.append([RegEx.create_from_string(q[0]), q[1]])
	for q: Array in _taps:
		t = (q[0] as RegEx).sub(t, q[1], true)
	return t


## Screen px per page px for this window. size: the player's own UI size, percent.
static func update(view: Vector2, size: int) -> float:
	on = force > 0 or force == 0 and view.x > view.y and has_mouse()
	if not on:
		return view.x / 720.0
	var dots := maxf(1.0, DisplayServer.screen_get_scale()) if OS.has_feature("web") else 1.0
	var css := view / dots
	var z := maxf(1.0, roundf(minf(css.x / 1400.0, css.y / 800.0) * 4.0) / 4.0) * size / 100.0      # quarter steps, as on the web
	return minf(z, minf(css.x / LEAST.x, css.y / LEAST.y)) * dots / C
