class_name GameTitle
extends Control
## "OREN'S EYE" in cut stone, the O being the Seeing Stone's eye: it blinks and glances aside now and then
## (assets/start/title.png, tools/start2/logo.py: open, half shut, shut, looking aside). Looks only.

const SHEET := "res://assets/start/title.png"
const CELL := Vector2(150, 66)
const ZOOM := 4.0
const BLINK := [[0.12, 1], [0.24, 2], [0.36, 1]]
const LOOK_S := 0.8

var _sheet: Texture2D = load(SHEET)
var _t := 0.0
var _next := 1.5
var _looks := false                      # this time it glances aside instead of blinking
var _frame := 0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = CELL * ZOOM


func _process(delta: float) -> void:
	_t += delta
	var e := _t - _next
	var f := 0
	if e >= 0.0:
		if _looks:
			f = 3 if e < LOOK_S else 0
		else:
			for b: Array in BLINK:
				if e < b[0]:
					f = b[1]
					break
		if e > LOOK_S:
			_t = 0.0
			_next = randf_range(1.8, 4.5)
			_looks = randf() < 0.4
	if f != _frame:
		_frame = f
		queue_redraw()


func _draw() -> void:
	var to := get_global_transform_with_canvas()
	var ui := maxf(0.01, to.get_scale().x)
	var sz := CELL * floorf(ZOOM * ui) / ui
	draw_texture_rect_region(_sheet, Rect2(to.affine_inverse() * (to * ((size - sz) / 2.0)).round(), sz), Rect2(Vector2(0, CELL.y * _frame), CELL))
