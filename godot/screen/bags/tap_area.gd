class_name TapArea
extends Control
## A drawn page of things to tap (squares, the Journal's items): says where a finger tapped, and hands a slide over to the
## scrolling part it stands in, so a list can be scrolled from anywhere on it.

signal tapped(at: Vector2)

var _finger := -1
var _from := Vector2.ZERO


func _gui_input(e: InputEvent) -> void:
	var s := UiScroll.around(self)
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed:
			if _finger == -1:
				_finger = e.index
				_from = e.position
			return
		if s:
			s.let_go(e.index)
		if e.index == _finger:
			_finger = -1
			if e.position.distance_to(_from) <= UiScroll.SLOP * 2.0:
				tapped.emit(e.position)
	elif e is InputEventScreenDrag:
		accept_event()
		if s == null:
			return
		var y: float = (get_global_transform() * e.position).y
		if e.index == _finger and absf(e.position.y - _from.y) > UiScroll.SLOP:
			_finger = -1
			s.hand_over(e.index, y)
		else:
			s.slide(e.index, y)
