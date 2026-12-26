class_name MapWindow
extends Control
## The full map (js/minimap.js, the map screen): opens on where you are when you tap the minimap (or press M). Tabs show any
## other area you've explored; tapping a mark says what it is, where a way out leads and how hard it is there. The world
## goes on behind it, and you can keep walking.

signal opened
signal closed
signal picked(name: StringName)          # nothing in here is a thing the rules need to know about
signal pins_sized(size: String)

const PANEL_W := 700.0
const SIDE := 14.0
const FLOOR := 146.0                      # page px kept free at the bottom: the action bar
const HEAD := 84.0
const LEGEND := 92.0
const MOST := 940.0                      # so a talk still fits above it
const SHARE := 0.54                      # of the screen's height, for the map itself
const BUTTON := Vector2(76, 76)
# The areas in the order you meet them; one missing here goes last under its own name.
const TABS := {"crossroads": "Crossroads", "town1": "Town 1", "rat_tunnel": "Rat Tunnel", "graveyard": "Graveyard", "crypt": "Crypt",
	"wolfwood": "Wolfwood", "boar_cave": "Boar Cave", "chapel": "Chapel", "dungeon1": "Dungeon F1", "dungeon1_f2": "Dungeon F2"}

var state: GameState
var me := -1:
	set(v):
		me = v
		view.me = v
var view := MapView.new()
var pin_size := "S":
	set(v):
		pin_size = v
		view.pin_size = v
		if _size:
			_size.text = "Pins " + v
var _panel: Control
var _back := UiTheme.TouchButton.new()   # only when you came from the Menu
var _back_to := Callable()
var _title: Label
var _share: Label
var _tabs := MapTabs.new()
var _what: Label
var _level: Label
var _sub: Label
var _size: UiTheme.TouchButton
var _warming := false
var _t := 0.0
var _outside := OutsideTap.new()
var _w := PANEL_W                        # wider on a PC
var _shut: UiTheme.TouchButton
var _side: Array[UiTheme.TouchButton] = []       # +, -, pins


func setup(s: GameState, player_id: int) -> void:
	state = s
	view.setup(s, player_id)
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_title = UiTheme.label(_panel, UiTheme.TITLE, UiTheme.INK)
	_title.position = Vector2(SIDE + 4, 22)
	_back.mark = &"back"
	_back.size = Vector2(82, 72)
	_back.position = Vector2(8, 8)
	_back.visible = false
	_back.pressed.connect(func() -> void: _back_to.call())
	_panel.add_child(_back)
	_share = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	var shut := _button("Close", close)
	shut.size = Vector2(130, 72)
	_shut = shut
	_tabs.position = Vector2(SIDE, HEAD)
	_tabs.picked.connect(func(id: String) -> void:
		view.open_area(state.map.id if id == "" else id)
		_refresh())
	_panel.add_child(_tabs)
	view.position = Vector2(SIDE, HEAD + MapTabs.H + 8)
	view.tapped.connect(func(_m: Dictionary) -> void: _legend())
	_panel.add_child(view)
	for b: Array in [["+", func() -> void: view.step(1)], ["−", func() -> void: view.step(-1)]]:
		var z := _button(b[0], b[1])
		z.font_size = 40
		z.size = BUTTON
		_side.append(z)
	_size = _button("Pins S", func() -> void:
		pin_size = {"S": "M", "M": "L", "L": "S"}.get(pin_size, "S")
		pins_sized.emit(pin_size)
		view.look())
	_size.font_size = UiTheme.SMALL
	_size.size = BUTTON
	_side.append(_size)
	_what = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_level = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK)
	_sub = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM, true)
	s.events.listen(_on_event)


## Shows a Back arrow that does this; an empty Callable takes it away.
func back_to(where: Callable) -> void:
	_back_to = where
	_back.visible = where.is_valid()
	_title.position.x = SIDE + 4 + (84.0 if _back.visible else 0.0)
	if is_open():
		_refresh()


func _button(text: String, press: Callable) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.text = text
	b.pressed.connect(press)
	_panel.add_child(b)
	return b


func layout(page_size: Vector2) -> void:
	size = page_size
	var rest := view.position.y + LEGEND
	var tall := minf(page_size.y * SHARE, minf(MOST, page_size.y - FLOOR - 8.0) - rest)
	_w = PANEL_W
	if Pc.on:                                # in the middle and larger, between the frames and the minimap when there's room
		_w = clampf(page_size.x - 2.0 * (Pc.MENU_X + 100.0), PANEL_W, 1400.0)
		tall = page_size.y - Pc.WIN_FLOOR - Pc.EDGE - rest
	view.size = Vector2(_w - SIDE * 2, roundf(tall))
	_panel.size = Vector2(_w, view.size.y + rest)
	_panel.position = Vector2(roundf((page_size.x - _w) / 2.0), page_size.y - (Pc.WIN_FLOOR if Pc.on else FLOOR) - _panel.size.y)
	_tabs.size = Vector2(_w - SIDE * 2, MapTabs.H)
	_shut.position = Vector2(_w - 130 - 8, 8)
	for i in _side.size():
		_side[i].position = Vector2(_w - SIDE - 8 - BUTTON.x, view.position.y + 8 + i * (BUTTON.y + 8))
	_panel.queue_redraw()
	if is_open():
		view.refresh()
		_legend()


func covers(p: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(p)


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


func open() -> void:
	_end_warm()
	if Places.of(state.map.id).is_empty():
		return
	view.forget_fingers()
	_panel.visible = true
	view.open_area(state.map.id)
	_refresh()
	opened.emit()


func close() -> void:
	if is_open():
		_panel.visible = false
		view.forget_fingers()
		_outside.forget()
		closed.emit()


## A quick tap on the world closes it; steering leaves it open (as the bags do).
func _unhandled_input(e: InputEvent) -> void:
	if not Pc.on and is_open() and e is InputEventScreenTouch:
		var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if _outside.heard(e, at, covers(at)):
			close()


## Draws it once, nearly invisible, so the first real opening costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible or Places.of(state.map.id).is_empty():
		return
	_warming = true
	UiTheme.ghost(self, true)
	_panel.visible = true
	view.open_area(state.map.id)
	_refresh()
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	_end_warm()


func _end_warm() -> void:
	if _warming:
		_warming = false
		_panel.visible = false
		UiTheme.ghost(self, false)


## The areas you've seen something of, the one you're in always.
func _known() -> Array[String]:
	var p := state.player(me)
	var out: Array[String] = []
	for id: String in TABS.keys() + Places.all().areas.keys():
		if not out.has(id) and (id == state.map.id or p.explored.has(id) and p.explored[id].has(255)):
			out.append(id)
	return out


func _refresh() -> void:
	var ids := _known()
	var names: Array[String] = []
	for id in ids:
		names.append(TABS.get(id, Places.of(id).name))
	_tabs.show_tabs(ids, names, view.area, state.map.id)
	_title.text = Places.of(view.area).name
	_share.text = "%d%% explored" % Explored.percent(state.player(me), view.area)
	_share.position = Vector2(_title.position.x + UiTheme.text_width(_title, _title.text, UiTheme.TITLE) + 16, 34)
	_legend()


## What's under the map: the picked mark, or how to use it.
func _legend() -> void:
	var y := view.position.y + view.size.y + 10
	var m := view.picked
	var p := state.player(me)
	_what.visible = not m.is_empty()
	_level.visible = _what.visible
	_sub.position = Vector2(SIDE + 6, y + (38 if _what.visible else 8))
	_sub.size = Vector2(_w - SIDE * 2 - 12, 30)
	if m.is_empty():
		_sub.text = Pc.words("Tap a mark to see what it is." if view.here() else "You are not in this area. Tap Here to go back to you.")
		return
	var to := Places.of(m.to) if m.to != "" else {}
	_what.text = m.name if to.is_empty() else str(to.name)
	_what.position = Vector2(SIDE + 6, y)
	_level.position = Vector2(_what.position.x + UiTheme.text_width(_what, _what.text, UiTheme.HEAD) + 14, y + 4)
	_level.text = ""
	if not to.is_empty():
		var lv: Variant = to.levels
		_level.text = "Safe" if lv == null else "Level %d" % lv[0] if lv[1] <= lv[0] else "Levels %d-%d" % [lv[0], lv[1]]
		_level.add_theme_color_override(&"font_color", UiTheme.BETTER if lv == null else UiTheme.con(clampi(p.lvl, int(lv[0]), int(lv[1])) - p.lvl))
	var what: String = m.sub if m.sub != "" else MapMarks.WHAT[m.icon]
	_sub.text = "%s · %s" % [what, MapMarks.way_to(p, m)] if view.here() \
		else "%s · %s side of %s" % [what, MapMarks.WAY[m.rot], Places.of(view.area).name] if m.icon == "exit" else "%s · in %s" % [what, Places.of(view.area).name]


func _process(delta: float) -> void:
	if not is_open():
		return
	_t += delta
	if _t >= MapMarks.EVERY:                                # how far it is, as you walk
		_t = 0.0
		_legend()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me or not is_open():
		return
	match kind:
		&"explored":
			if d.area == view.area:
				view.refresh()
			_refresh()
		&"area_changed":
			if view.area == d.from:                         # it was showing where you were: it comes along
				view.open_area(d.area)
			_refresh()
		&"quest_changed", &"tut_changed", &"soul_back", &"souls_moved":
			view.look()
			_legend()
		&"died":
			close()
