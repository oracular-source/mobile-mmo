class_name MapView
extends Control
## The map you move around in (js/minimap.js, the map screen): one finger drags (and a flick carries on a little), two pinch,
## the wheel zooms round the cursor, a quick tap picks a mark. Shows one area; which one, and the words about a mark, are the
## map window's.

signal tapped(mark: Dictionary)          # {} = nothing there

const STEPS: Array[float] = [0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 9.0]   # times "the whole area fits"
const PAST := 2.0                        # tiles you can drag past the edge
const SLOP := 14.0
const REACH := 40.0                      # page px round a mark that count as it
const EASE_S := 0.18

var state: GameState
var me := -1
var area := ""
var middle := Vector2.ZERO               # the tile in the middle of the view
var zoom := 1.0
var pin_size := "S"
var picked: Dictionary = {}
var marks: Array[Dictionary] = []
var _map := AreaMap.new()
var _pins := Control.new()
var _over := Control.new()
var _t := 0.0
var _fingers := {}
var _tap := false
var _moved := false
var _pinch := {}                         # {gap, zoom, tile}
var _speed := Vector2.ZERO               # page px a second, for the flick
var _last_ms := 0
var _ease := {}                          # {from, to, t, at}
var _you := []
var _friends: Array[Vector2] = []


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_map)
	for c: Control in [_pins, _over]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(c)
	_pins.draw.connect(_draw_pins)
	_over.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_over.draw.connect(_draw_over)


func here() -> bool:
	return area == state.map.id


## Opens an area: centred on you if you're in it, else on the middle of what you've seen of it.
func open_area(id: String) -> void:
	area = id
	picked = {}
	_ease = {}
	_speed = Vector2.ZERO
	refresh()
	center()


func center() -> void:
	var p := state.player(me)
	if here():
		middle = p.pos() / GameMap.T
	else:
		var w := int(_map.tiles().x)
		var a := Explored.tiles(p, area)
		var lo := Vector2(INF, INF)
		var hi := Vector2(-INF, -INF)
		for i in a.size():
			if a[i]:
				var q := Vector2(i % w, i / w)
				lo = lo.min(q)
				hi = hi.max(q)
		middle = (lo + hi + Vector2.ONE) / 2.0 if lo.x <= hi.x else _map.tiles() / 2.0
	_place()


## More explored, or the marks changed.
func refresh() -> void:
	var p := state.player(me)
	if p == null or area == "":
		return
	_map.show_area(area, p)
	look()
	_place()


func look() -> void:
	marks = MapMarks.list(state, state.player(me), area)
	_friends.assign(MapMarks.friends(state, me) if here() else [])
	if not picked.is_empty():                              # still there? it may have moved (the wizard) or been answered
		var was := picked
		picked = {}
		for m in marks:
			if m.name == was.name and (m.goal or m.x == was.x and m.y == was.y):
				picked = m
	_pins.queue_redraw()
	_over.queue_redraw()


## Page px a tile.
func tile() -> float:
	var t := _map.tiles()
	return minf(size.x / t.x, size.y / t.y) * zoom if t.x > 0.0 else 1.0


func to_view(q: Vector2) -> Vector2:
	return size / 2.0 + (q - middle) * tile()


func _tile_at(v: Vector2) -> Vector2:
	return middle + (v - size / 2.0) / tile()


## Keeps the area in the view: one that fits stays whole in the middle, a zoomed one can't drift far off its edge.
func _place() -> void:
	var s := tile()
	for k in 2:
		var half := size[k] / 2.0 / s
		var all := _map.tiles()[k]
		middle[k] = all / 2.0 if all <= half * 2.0 + 0.01 else clampf(middle[k], half - PAST, all - half + PAST)
	_map.set_scale_px(s)
	_map.position = to_view(Vector2.ZERO)
	_pins.queue_redraw()
	_over.queue_redraw()


func zoom_to(z: float, at: Vector2) -> void:
	var under := _tile_at(at)
	zoom = clampf(z, STEPS[0], STEPS[-1])
	middle = under - (at - size / 2.0) / tile()
	_place()


## The next step, easing there, round a spot of the view (default: the picked mark, or you, if in sight; else the middle).
func step(d: int, at := Vector2.INF) -> void:
	if at == Vector2.INF:
		var q := Vector2(picked.x, picked.y) if not picked.is_empty() else state.player(me).pos() / GameMap.T if here() else middle
		at = to_view(q)
		if not Rect2(Vector2.ZERO, size).has_point(at):
			at = size / 2.0
	var now: float = _ease.get("to", zoom)
	var next := now
	for z in STEPS if d > 0 else _backwards():
		if z > now * 1.02 if d > 0 else z < now / 1.02:
			next = z
			break
	_speed = Vector2.ZERO
	_ease = {"from": zoom, "to": next, "t": 0.0, "at": at}


static func _backwards() -> Array[float]:
	var r := STEPS.duplicate()
	r.reverse()
	return r


func _process(delta: float) -> void:
	if not is_visible_in_tree() or area == "":
		return
	_t += delta
	if _t >= MapMarks.EVERY:
		_t = 0.0
		look()
	if not _ease.is_empty():
		_ease.t += delta
		var k := minf(1.0, _ease.t / EASE_S)
		zoom_to(_ease.from * pow(_ease.to / _ease.from, 1.0 - (1.0 - k) * (1.0 - k)), _ease.at)
		if k >= 1.0:
			_ease = {}
	elif _fingers.is_empty() and _speed != Vector2.ZERO:   # a flick slows down over about a third of a second
		middle -= _speed * minf(delta, 0.04) / tile()
		_speed *= exp(-delta / 0.09)
		if _speed.length() < 40.0:
			_speed = Vector2.ZERO
		_place()
	var p := state.player(me)
	var you := [p.pos(), p.face] if here() else []
	if you != _you:
		_you = you
		_over.queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), AreaMap.FOG)


func _unit() -> float:
	return MapMarks.unit(self, pin_size) * clampf(1.0 + zoom * 0.5, 1.5, 2.0)


## Pins on the area's edge are drawn whole, just inside it.
func _spot(m: Dictionary) -> Vector2:
	var edge := 5.0 * _unit() / tile()
	var t := _map.tiles()
	return to_view(Vector2(clampf(m.x, edge, maxf(edge, t.x - edge)), clampf(m.y, edge, maxf(edge, t.y - edge))))


func _draw_pins() -> void:
	var s := maxf(0.01, get_global_transform_with_canvas().get_scale().x)
	var u := roundf(_unit() * s) / s
	for m in marks:
		if not picked.is_empty() and m == picked:
			_pins.draw_arc(_spot(m), 6.5 * u, 0, TAU, 32, UiTheme.FRESH, 3.0, true)
		MapMarks.draw_icon(_pins, m, _spot(m), u)


func _draw_over() -> void:
	var box := Rect2(Vector2.ZERO, size)
	var rim := box.grow(-14.0)
	for m in marks:
		if m.goal and not box.has_point(_spot(m)):
			MapMarks.draw_rim(_over, rim, to_view(Vector2(m.x, m.y)), MapMarks.PAGE_PX * 1.4, m.col)
	var u := _unit()
	for f in _friends:
		MapMarks.draw_shape(_over, "friend", to_view(f), 0.0, u * 1.8 * 24.0 / 20.0, MapMarks.FRIEND)
	if here():
		var p := state.player(me)
		var at := to_view(p.pos() / GameMap.T)
		if box.has_point(at):
			MapMarks.draw_you(_over, p, at, u)
		else:
			MapMarks.draw_rim(_over, rim, at, MapMarks.PAGE_PX * 1.4, Color.WHITE)


func forget_fingers() -> void:
	_fingers.clear()
	_pinch = {}
	_speed = Vector2.ZERO


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		accept_event()
		step(1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else -1, e.position)
	elif e is InputEventScreenTouch:
		accept_event()
		if e.pressed:
			_press(e)
		elif _fingers.has(e.index):
			_let_go(e)
	elif e is InputEventScreenDrag and _fingers.has(e.index):
		accept_event()
		_drag(e)


func _press(e: InputEventScreenTouch) -> void:
	_fingers[e.index] = e.position
	_ease = {}
	_speed = Vector2.ZERO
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
		_last_ms = Time.get_ticks_msec()
		return
	_fingers[e.index] = e.position
	if _fingers.size() == 2 and not _pinch.is_empty():
		zoom = clampf(_pinch.zoom * _gap() / _pinch.gap, STEPS[0], STEPS[-1])
		middle = _pinch.tile - (_between() - size / 2.0) / tile()
		_place()
	elif _fingers.size() == 1:
		var now := Time.get_ticks_msec()
		_speed = _speed.lerp((e.position - was) * 1000.0 / maxf(1.0, now - _last_ms), 0.4)
		_last_ms = now
		middle -= (e.position - was) / tile()
		_place()


func _let_go(e: InputEventScreenTouch) -> void:
	_fingers.erase(e.index)
	_pinch = {}
	if not _fingers.is_empty():
		_moved = true                                      # the finger left after a pinch goes on dragging, never taps
		_speed = Vector2.ZERO
		_last_ms = Time.get_ticks_msec()
		return
	if _tap:
		_pick(e.position)
	if not _moved or Time.get_ticks_msec() - _last_ms > 60 or _speed.length() < 150.0:
		_speed = Vector2.ZERO


func _pick(at: Vector2) -> void:
	var best := {}
	var near := REACH
	for m in marks:
		var d := _spot(m).distance_to(at)
		if d < near:
			near = d
			best = m
	picked = {} if best == picked else best
	_pins.queue_redraw()
	tapped.emit(picked)


func _gap() -> float:
	var f: Array = _fingers.values()
	return (f[0] as Vector2).distance_to(f[1])


func _between() -> Vector2:
	var f: Array = _fingers.values()
	return ((f[0] as Vector2) + f[1]) / 2.0
