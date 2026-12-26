class_name DragTap
extends Control
## Something you can tap or pick up and carry with a finger (a spell in the list, a slot of the bar's copy). In a sliding page
## a thumb going up or down slides the page; sideways picks the thing up. All spots are in the canvas (screen) px.

signal tapped
signal lifted(at: Vector2)
signal carried(at: Vector2)
signal dropped(at: Vector2)              # Vector2.INF: the touch was taken away

enum Doing { NOTHING, PRESS, CARRY, SLIDE }

var can_lift := true
var _doing := Doing.NOTHING
var _finger := -1
var _from := Vector2.ZERO


func pressed_now() -> bool:
	return _doing == Doing.PRESS


func _gui_input(e: InputEvent) -> void:
	if not e is InputEventScreenTouch and not e is InputEventScreenDrag:
		return
	accept_event()
	var at: Vector2 = get_global_transform() * e.position
	var page := UiScroll.around(self)
	if e is InputEventScreenDrag:
		if e.index != _finger:
			return
		if _doing == Doing.PRESS and e.position.distance_to(_from) > UiScroll.SLOP:
			var d: Vector2 = e.position - _from
			if page and absf(d.y) >= absf(d.x):
				_do(Doing.SLIDE)
				page.hand_over(e.index, at.y)
			elif can_lift:
				_do(Doing.CARRY)
				lifted.emit(at)
		elif _doing == Doing.CARRY:
			carried.emit(at)
		elif _doing == Doing.SLIDE and page:
			page.slide(e.index, at.y)
	elif e.pressed and _finger == -1:
		_finger = e.index
		_from = e.position
		_do(Doing.PRESS)
	elif not e.pressed and e.index == _finger:
		_finger = -1
		var was := _doing
		_do(Doing.NOTHING)
		if was == Doing.SLIDE and page:
			page.let_go(e.index)
		elif was == Doing.CARRY:
			dropped.emit(Vector2.INF if e.canceled else at)
		elif was == Doing.PRESS and not e.canceled and Rect2(Vector2.ZERO, size).has_point(e.position):
			tapped.emit()


func _do(what: Doing) -> void:
	_doing = what
	queue_redraw()
