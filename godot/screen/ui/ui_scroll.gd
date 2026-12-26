class_name UiScroll
extends Control
## A part of a window that slides up and down under a finger, with a flick (Godot's own ScrollContainer only hears the first
## finger). Put things in `content` and say how tall it is (`fit`). A button inside still takes a tap; slide on it and it hands
## the finger over (UiTheme.TouchButton does that by itself, others call `hand_over`).

const SLOP := 14.0
const SLOW := 0.3                        # seconds a flick takes to die down (roughly)
const BAR := 5.0

var content := Control.new()
var tall := 0.0
var _y := 0.0
var _finger := -1
var _at := 0.0
var _moved := false
var _speed := 0.0
var _last_ms := 0


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(content)


## The scroll part a control sits in, null if none.
static func around(c: Node) -> UiScroll:
	var n := c.get_parent()
	while n and not n is UiScroll:
		n = n.get_parent()
	return n as UiScroll


## The content is this tall now. top: start at the top again (another page).
func fit(height: float, top := false) -> void:
	tall = height
	content.size = Vector2(size.x, height)
	if top:
		_y = 0.0
		_speed = 0.0
	_place()


func most() -> float:
	return maxf(0.0, tall - size.y)


func offset() -> float:
	return _y


func at_end() -> bool:
	return _y >= most() - 2.0


func to(y: float) -> void:
	_y = y
	_speed = 0.0
	_place()


## What was above went away or came in: moves along with it, without stopping a flick.
func slip(by: float) -> void:
	_y += by
	_place()


## Brings a stretch of the content into view (a slot that was just picked).
func show_part(from: float, height: float) -> void:
	to(clampf(_y, from + height - size.y, from))


func _place() -> void:
	_y = clampf(_y, 0.0, most())
	content.position.y = -roundf(_y)
	queue_redraw()


## A finger that began on something inside is really scrolling. global_y: where it is, in this control's canvas.
func hand_over(finger: int, global_y: float) -> void:
	_finger = finger
	_at = global_y
	_moved = true
	_speed = 0.0
	_last_ms = Time.get_ticks_msec()


func slide(finger: int, global_y: float) -> void:
	if finger != _finger:
		return
	var scale_y := maxf(0.01, get_global_transform().get_scale().y)
	var d := (global_y - _at) / scale_y
	if not _moved:
		if absf(d) < SLOP:
			return
		_moved = true
		_at = global_y
		_last_ms = Time.get_ticks_msec()
		return
	var now := Time.get_ticks_msec()
	_speed = lerpf(_speed, -d * 1000.0 / maxf(1.0, now - _last_ms), 0.4)
	_last_ms = now
	_at = global_y
	_y -= d
	_place()


func let_go(finger: int) -> void:
	if finger == _finger:
		_finger = -1
		if not _moved or Time.get_ticks_msec() - _last_ms > 60:
			_speed = 0.0


func _process(delta: float) -> void:
	if _finger == -1 and _speed != 0.0:
		_y += _speed * minf(delta, 0.05)
		_speed *= exp(-delta * 3.0 / SLOW / 3.0)
		if absf(_speed) < 20.0 or _y <= 0.0 or _y >= most():
			_speed = 0.0
		_place()


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		accept_event()
		to(_y + (-90.0 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 90.0))
	elif e is InputEventScreenTouch:
		accept_event()
		if e.pressed and _finger == -1:
			_finger = e.index
			_moved = false
			_speed = 0.0
			_at = (get_global_transform() * e.position).y
		elif not e.pressed:
			let_go(e.index)
	elif e is InputEventScreenDrag:
		accept_event()
		slide(e.index, (get_global_transform() * e.position).y)


## A thin mark at the right edge while there is more than fits. Drawn under the content's own things, in the gap beside them.
func _draw() -> void:
	if most() <= 0.0:
		return
	var h := maxf(40.0, size.y * size.y / tall)
	draw_rect(Rect2(size.x - BAR, (size.y - h) * _y / most(), BAR, h), UiTheme.IRON)
