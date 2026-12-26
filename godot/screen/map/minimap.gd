class_name Minimap
extends Control
## The minimap, top right under your target (js/minimap.js drawMinimap): the ground around you as far as you've explored,
## what's marked on it, you in the middle, and arrows on the rim to the ways out and your quest. Tap it for the map.
## One finger drags it, two pinch it closer or wider (kept while you play); it glides back to you when you start walking or
## leave it alone. Walking only moves the picture; the marks are redrawn when one changes, the pointer and arrows when you move.

signal pressed

const SIZE := Vector2(218, 218)
const AT_Y := 216.0                       # page px: under your target's effects (more rows of them push it down) and the quest line
const RIGHT := 11.0
const EDGE := 3.0
const STRIP := 32.0                       # the area's name
const TILE := 3.75                        # page px a tile
const ZOOM := Vector2(0.6, 3.0)           # pinched: times that
const SLOP := 14.0                        # page px a tap may slide
const CALM_S := 4.0                       # moved off you and left alone this long, it goes back
const STILL_S := 0.25                     # you stood at least this long: the next step is "started walking"
const GLIDE := 9.0                        # how fast it goes back (a third of a second or so)
const PINCH_REACH := 110.0                # with one finger on it, the other may land this far outside: it is a small map
const FOLLOW := Vector2.INF

var state: GameState
var me := -1
var pin_size := "S"
var _clip := Control.new()
var _map := AreaMap.new()
var _pins := Control.new()
var _over := Control.new()
var _name: Label
var _marks: Array[Dictionary] = []
var _friends: Array[Vector2] = []
var _u := 1.0
var _t := 0.0
var _off: Array[bool] = []                # which marks are off the edge: those get an arrow instead of their picture
var _drawn := []                          # where you stood and looked when the arrows were last drawn
var zoom := 1.0
var _middle := FOLLOW                     # the tile in the middle after a drag; FOLLOW = you
var _going_back := false
var _fingers := {}                        # touch index -> where
var _tap := false
var _moved := false
var _pinch := {}                          # {gap, zoom, tile}
var _left_t := 0.0                        # seconds since the last finger left
var _still := 0.0


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	size = SIZE
	mouse_filter = Control.MOUSE_FILTER_STOP
	_clip.position = Vector2(EDGE, EDGE)
	_clip.size = SIZE - Vector2(EDGE * 2.0, EDGE * 2.0 + STRIP)
	_clip.clip_contents = true
	_clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_clip)
	_clip.add_child(_map)
	for c: Control in [_pins, _over]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_clip.add_child(c)
	_pins.draw.connect(_draw_pins)
	_over.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_over.draw.connect(_draw_over)
	_name = UiTheme.label(self, UiTheme.SMALL, UiTheme.INK)
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_name.clip_text = true
	_name.position = Vector2(EDGE, SIZE.y - EDGE - STRIP)
	_name.size = Vector2(SIZE.x - EDGE * 2.0, STRIP)
	s.events.listen(_on_event)
	refresh()


func layout(page_size: Vector2) -> void:
	size = Pc.MAP if Pc.on else SIZE
	_clip.size = size - Vector2(EDGE * 2.0, EDGE * 2.0 + STRIP)
	_name.position = Vector2(EDGE, size.y - EDGE - STRIP)
	_name.size = Vector2(size.x - EDGE * 2.0, STRIP)
	queue_redraw()
	position = Vector2(page_size.x - size.x - (Pc.EDGE if Pc.on else RIGHT), Pc.EDGE if Pc.on else AT_Y)
	refresh()


func set_me(id: int) -> void:
	me = id
	follow()
	refresh()


func covers(page_pos: Vector2) -> bool:
	return is_visible_in_tree() and _has_point(page_pos - position)


func _has_point(p: Vector2) -> bool:
	return Rect2(Vector2.ZERO, size).grow(PINCH_REACH if _fingers.size() == 1 else 0.0).has_point(p)


## Back on you at once.
func follow() -> void:
	_middle = FOLLOW
	_going_back = false
	_drawn = []


## Everything again: another area, more explored, a quest moved on.
func refresh() -> void:
	var p := state.player(me)
	if p == null or state.map == null:
		return
	_map.show_area(state.map.id, p)
	_name.text = state.map.display_name
	var s := maxf(0.01, get_global_transform_with_canvas().get_scale().x)
	# Whole screen pixels a tile at its usual size: the same everywhere on it.
	_map.set_scale_px(roundf(TILE * s) / s if zoom == 1.0 else TILE * zoom)
	_u = MapMarks.unit(self, pin_size)
	_look()
	_pins.queue_redraw()
	_drawn = []


func _look() -> bool:
	var p := state.player(me)
	var now := MapMarks.list(state, p, state.map.id)
	var them := MapMarks.friends(state, me)
	if now == _marks and them == _friends:
		return false
	_marks = now
	_friends = them
	return true


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"area_changed":
		follow()
	if kind in [&"explored", &"area_changed", &"quest_changed", &"tut_changed", &"soul_back", &"souls_moved", &"respawned"]:
		refresh()


func _tile() -> float:
	return _map.size.x / maxf(1.0, _map.tiles().x)


func _process(delta: float) -> void:
	var p := state.player(me)
	if not is_visible_in_tree() or p == null or _map.area == "":
		return
	_t += delta
	if _t >= MapMarks.EVERY:
		_t = 0.0
		if _look():
			_pins.queue_redraw()
			_drawn = []
	var s := maxf(0.01, get_global_transform_with_canvas().get_scale().x)
	_go_back(p, delta)
	var at := ((_clip.size / 2.0 - (p.pos() / GameMap.T if _middle == FOLLOW else _middle) * _tile()) * s).round() / s
	if at != _map.position:
		_map.position = at
		_pins.position = at
	var now := [at, p.face, p.pos() if _middle != FOLLOW else Vector2.ZERO]
	if now != _drawn:
		_drawn = now
		_over.queue_redraw()
		var off: Array[bool] = []
		for m in _marks:
			off.append(not _rim().has_point(at + Vector2(m.x, m.y) * _tile()))
		if off != _off:
			_off = off
			_pins.queue_redraw()


func _rim() -> Rect2:
	return Rect2(Vector2.ZERO, _clip.size).grow(-8.0)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), AreaMap.FOG)
	draw_rect(Rect2(EDGE, size.y - EDGE - STRIP, size.x - EDGE * 2.0, STRIP), UiTheme.PANEL)
	draw_rect(Rect2(EDGE, size.y - EDGE - STRIP, size.x - EDGE * 2.0, 2), UiTheme.IRON)
	draw_rect(Rect2(Vector2.ZERO, size).grow(-EDGE / 2.0), UiTheme.IRON, false, EDGE)


func _draw_pins() -> void:
	for i in _marks.size():
		var m := _marks[i]
		if i < _off.size() and not _off[i]:
			MapMarks.draw_icon(_pins, m, Vector2(m.x, m.y) * _tile(), _u)


func _draw_over() -> void:
	var p := state.player(me)
	if p == null:
		return
	var rim := _rim()
	for m in _marks:
		var at := _map.position + Vector2(m.x, m.y) * _tile()
		if (m.way or m.goal) and not rim.has_point(at):
			MapMarks.draw_rim(_over, rim, at, MapMarks.PAGE_PX, m.col)
	for f in _friends:
		MapMarks.draw_shape(_over, "friend", _map.position + f * _tile(), 0.0, _u * 1.8 * 24.0 / 20.0, MapMarks.FRIEND)
	var you := rim.get_center() if _middle == FOLLOW else _map.position + p.pos() / GameMap.T * _tile()
	if rim.has_point(you):
		MapMarks.draw_you(_over, p, you, _u)
	else:
		MapMarks.draw_rim(_over, rim, you, MapMarks.PAGE_PX, Color.WHITE)


## Dragged off you: when to go back, and the glide.
func _go_back(p: PlayerModel, delta: float) -> void:
	var set_off := p.moved and _still > STILL_S
	_still = 0.0 if p.moved else _still + delta
	if _middle == FOLLOW or not _fingers.is_empty():
		return
	_left_t += delta
	if set_off or _left_t > CALM_S:
		_going_back = true
	if _going_back:
		var to := p.pos() / GameMap.T
		_middle = _middle.lerp(to, 1.0 - exp(-GLIDE * delta))
		if _middle.distance_to(to) * _tile() < 1.0:
			follow()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		accept_event()
		_zoom_to(zoom * (1.25 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.8))
	elif e is InputEventScreenTouch:
		accept_event()
		if e.pressed:
			_press(e)
		elif _fingers.has(e.index):
			_let_go(e)
	elif e is InputEventScreenDrag and _fingers.has(e.index):
		accept_event()
		_drag(e)


func _tile_at(v: Vector2) -> Vector2:
	return (v - _clip.position - _map.position) / _tile()


## The tile in the middle, kept on the area.
func _look_at(q: Vector2) -> void:
	_middle = q.clamp(Vector2.ZERO, _map.tiles())


func _zoom_to(z: float) -> void:
	z = clampf(z, ZOOM.x, ZOOM.y)
	zoom = 1.0 if absf(z - 1.0) < 0.04 else z
	refresh()


func _press(e: InputEventScreenTouch) -> void:
	_fingers[e.index] = e.position
	_going_back = false
	_tap = _fingers.size() == 1
	_moved = false
	if _fingers.size() == 2:
		_pinch = {"gap": maxf(1.0, _gap()), "zoom": zoom, "tile": _tile_at(_between())}   # the tile between your fingers stays there


func _drag(e: InputEventScreenDrag) -> void:
	var was: Vector2 = _fingers[e.index]
	if _fingers.size() == 1 and not _moved:
		if e.position.distance_to(was) < SLOP:
			return
		_moved = true                                      # starts from here, so the map doesn't jump
		_tap = false
		_fingers[e.index] = e.position
		return
	_fingers[e.index] = e.position
	if _fingers.size() == 2 and not _pinch.is_empty():
		_zoom_to(_pinch.zoom * _gap() / _pinch.gap)
		if _middle != FOLLOW:                              # still on you: it only zooms, round you
			_look_at(_pinch.tile - (_between() - _clip.position - _clip.size / 2.0) / _tile())
	elif _fingers.size() == 1:
		var from := state.player(me).pos() / GameMap.T if _middle == FOLLOW else _middle
		_look_at(from - (e.position - was) / _tile())


func _let_go(e: InputEventScreenTouch) -> void:
	_fingers.erase(e.index)
	_pinch = {}
	_left_t = 0.0
	if not _fingers.is_empty():
		_moved = true                                      # the finger left after a pinch goes on dragging, never taps
		return
	if _tap and Rect2(Vector2.ZERO, size).has_point(e.position):      # slid off: changed your mind
		pressed.emit()


func _gap() -> float:
	var f: Array = _fingers.values()
	return (f[0] as Vector2).distance_to(f[1])


func _between() -> Vector2:
	var f: Array = _fingers.values()
	return ((f[0] as Vector2) + f[1]) / 2.0
