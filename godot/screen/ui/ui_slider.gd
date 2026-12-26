class_name UiSlider
extends Control
## A slider (volumes, zoom): `moved` while the thumb is on it, `let_go` when it lifts (a sound sample, a save).

signal moved(value: float)
signal let_go(value: float)

const H := 68.0
const KNOB := 15.0

var from := 0.0
var to := 100.0
var step := 1.0
var _v := 0.0
var _finger := -1


func _init(low := 0.0, high := 100.0, by := 1.0) -> void:
	custom_minimum_size.y = H
	size.y = H
	from = low
	to = high
	step = by


func set_value(v: float) -> void:
	if _finger == -1 and v != _v:
		_v = v
		queue_redraw()


func _draw() -> void:
	var y := size.y / 2.0
	var x := KNOB + (size.x - KNOB * 2.0) * (_v - from) / maxf(0.001, to - from)
	draw_style_box(UiTheme.box(UiTheme.WELL_FULL, UiTheme.IRON), Rect2(0, y - 6, size.x, 12))
	draw_rect(Rect2(3, y - 3, x, 6), UiTheme.BONE)
	draw_circle(Vector2(x, y), KNOB, UiTheme.BONE if _finger == -1 else Color.WHITE)


func _set_from(x: float) -> void:
	var v := clampf(snappedf(from + (x - KNOB) / (size.x - KNOB * 2.0) * (to - from), step), from, to)
	if v != _v:
		_v = v
		queue_redraw()
		moved.emit(v)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed and _finger == -1:
			_finger = e.index
			_set_from(e.position.x)
			queue_redraw()
		elif not e.pressed and e.index == _finger:
			_finger = -1
			queue_redraw()
			let_go.emit(_v)
	elif e is InputEventScreenDrag and e.index == _finger:
		accept_event()
		_set_from(e.position.x)
