class_name OutsideTap
extends RefCounted
## A quick tap on the world closes an open window; steering or holding leaves it open, so you can walk out of trouble while you
## look. Feed it the touches nothing else took, in page px; true = that was a closing tap.

const TAP_MS := 300
const TAP_SLOP := 16.0

var _touch := -1
var _at := Vector2.ZERO
var _t := 0


func heard(e: InputEventScreenTouch, at: Vector2, on_window: bool) -> bool:
	if e.pressed:
		if _touch == -1 and not on_window:
			_touch = e.index
			_at = at
			_t = Time.get_ticks_msec()
		return false
	if e.index != _touch:
		return false
	_touch = -1
	return Time.get_ticks_msec() - _t < TAP_MS and at.distance_to(_at) < TAP_SLOP


func forget() -> void:
	_touch = -1
