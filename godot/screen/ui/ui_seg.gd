class_name UiSeg
extends Control
## A row of choices, one of them on (the web's .seg and .tabs): iron plates, the one that's on has a bone edge.

signal picked(value: Variant)

const H := 75.0
const GAP := 8.0

var font_size := 25
var weights: Array = []                  # how wide each is against the others; empty = all the same
var quiet := false                       # tabs: the ones that are off are only an outline
var due := -1                            # this one pulses gold: something waits behind it
var _choices: Array = []                 # [value, words]
var _on: Variant
var _down := -1
var _finger := -1
var _from := Vector2.ZERO


func _init(choices: Array = [], on: Variant = null) -> void:
	custom_minimum_size.y = H
	size.y = H
	_choices = choices
	_on = on


func set_choices(choices: Array, on: Variant) -> void:
	_choices = choices
	_on = on
	queue_redraw()


func turn_on(value: Variant) -> void:
	if value != _on:
		_on = value
		queue_redraw()


func value() -> Variant:
	return _on


## Where choice i stands.
func box(i: int) -> Rect2:
	return _box(i)


func _box(i: int) -> Rect2:
	var room := size.x - GAP * (_choices.size() - 1)
	if weights.is_empty():
		var w := room / _choices.size()
		return Rect2(i * (w + GAP), 0, w, size.y)
	var all: float = weights.reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	var before: float = weights.slice(0, i).reduce(func(a: float, b: float) -> float: return a + b, 0.0)
	return Rect2(room * before / all + i * GAP, 0, room * float(weights[i]) / all, size.y)


func _process(_d: float) -> void:
	if due >= 0 and is_visible_in_tree():
		queue_redraw()


func _draw() -> void:
	var font := get_theme_default_font()
	for i in _choices.size():
		var r := _box(i)
		var on: bool = _choices[i][0] == _on
		var edge := UiTheme.FRESH.darkened(0.25 - 0.25 * sin(Time.get_ticks_msec() / 190.0)) if i == due else UiTheme.BONE if on else UiTheme.IRON_DIM if quiet else UiTheme.IRON
		draw_style_box(UiTheme.box(UiTheme.BUTTON_DOWN if on or i == _down else Color.TRANSPARENT if quiet else UiTheme.BUTTON, edge), r)
		var text := str(_choices[i][1])
		var w := UiTheme.text_width(self, text, font_size)
		var y := r.size.y / 2.0 + (font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
		draw_string(font, Vector2(r.position.x + (r.size.x - w) / 2.0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size,
			UiTheme.FRESH if i == due else Color.WHITE if on else UiTheme.DIM)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed and _finger == -1:
			_finger = e.index
			_from = e.position
			for i in _choices.size():
				if _box(i).has_point(e.position):
					_down = i
			queue_redraw()
		elif not e.pressed and e.index == _finger:
			var was := _down
			_forget()
			if was >= 0 and _box(was).has_point(e.position):
				picked.emit(_choices[was][0])
		if not e.pressed:
			var s := UiScroll.around(self)
			if s:
				s.let_go(e.index)
	elif e is InputEventScreenDrag:
		accept_event()
		var s := UiScroll.around(self)
		if s and e.index == _finger and absf(e.position.y - _from.y) > UiScroll.SLOP:
			_forget()
			s.hand_over(e.index, (get_global_transform() * e.position).y)
		elif s:
			s.slide(e.index, (get_global_transform() * e.position).y)


func _forget() -> void:
	_down = -1
	_finger = -1
	queue_redraw()
