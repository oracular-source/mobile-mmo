class_name DragStick
extends Control
## The visible drag stick (js/render.js:1876; Settings, Drag stick): a ring where your thumb landed and a knob toward where it is
## now, only while it steers.

const R := 75.0                           # page px (web 40)
const KNOB := 30.0
const RIM := Color("#c9a227")

var router: Node
var hud: Control
var on := false
var _was := []


func setup(r: Node, h: Control) -> void:
	router = r
	hud = h
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _process(_d: float) -> void:
	var now: Array = router.steering() if on else []
	if now != _was:
		_was = now
		queue_redraw()


func _draw() -> void:
	if _was.is_empty():
		return
	var at: Vector2 = _was[0] / hud.ui
	draw_circle(at, R, Color(0.078, 0.071, 0.102, 0.35))
	draw_arc(at, R, 0.0, TAU, 48, Color(RIM, 0.35), 4.0, true)
	draw_circle(at + ((_was[1] - _was[0]) / hud.ui).limit_length(R), KNOB, Color(RIM, 0.7))
