class_name Minimap
extends Control
## The minimap, top right under your target (js/minimap.js drawMinimap): the ground around you as far as you've explored,
## what's marked on it, you in the middle, and arrows on the rim to the ways out and your quest. Tap it for the map.
## Walking only moves the picture; the marks are redrawn when one changes, the pointer and arrows when you move.

signal pressed

const SIZE := Vector2(208, 214)
const AT_Y := 98.0                        # page px: under the target's bar
const RIGHT := 8.0
const EDGE := 3.0
const STRIP := 32.0                       # the area's name
const TILE := 3.7                         # page px a tile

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
var _finger := -1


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
	position = Vector2(page_size.x - SIZE.x - RIGHT, AT_Y)
	refresh()


func set_me(id: int) -> void:
	me = id
	refresh()


func covers(page_pos: Vector2) -> bool:
	return is_visible_in_tree() and Rect2(position, size).has_point(page_pos)


## Everything again: another area, more explored, a quest moved on.
func refresh() -> void:
	var p := state.player(me)
	if p == null or state.map == null:
		return
	_map.show_area(state.map.id, p)
	_name.text = state.map.display_name
	var s := maxf(0.01, get_global_transform_with_canvas().get_scale().x)
	_map.set_scale_px(roundf(TILE * s) / s)                 # whole screen pixels a tile: the same everywhere on it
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
	var at := ((_clip.size / 2.0 - p.pos() / GameMap.T * _tile()) * s).round() / s
	if at != _map.position:
		_map.position = at
		_pins.position = at
	var now := [at, p.face]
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
	MapMarks.draw_you(_over, p, rim.get_center(), _u)


func _gui_input(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	accept_event()
	if e.pressed:
		_finger = e.index
	elif e.index == _finger:
		_finger = -1
		if Rect2(Vector2.ZERO, size).has_point(e.position):      # slid off: changed your mind
			pressed.emit()
