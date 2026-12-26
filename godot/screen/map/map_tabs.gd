class_name MapTabs
extends Control
## The row over the map: Here (back to you), then every area you've explored. Slides sideways under your finger; a tap picks.

signal picked(id: String)                # "" = Here

const H := 72.0
const GAP := 6.0
const SLOP := 12.0

var _ids: Array[String] = []
var _names: Array[String] = []
var _on := ""
var _here := ""
var _x := 0.0
var _finger := -1
var _from := Vector2.ZERO
var _x0 := 0.0
var _slid := false


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP


func show_tabs(ids: Array[String], names: Array[String], on: String, here: String) -> void:
	if ids == _ids and on == _on and here == _here:
		return
	var moved := on != _on
	_ids = ids
	_names = names
	_on = on
	_here = here
	if moved and _finger == -1:                             # the one that's on stays in sight
		var r := _rects()[maxi(0, ids.find(on)) + 1]
		_x = _fit(clampf(_x, r.end.x - size.x, r.position.x))
	queue_redraw()


func _rects() -> Array[Rect2]:
	var out: Array[Rect2] = []
	var x := 0.0
	for t: String in ["Here"] + _labels():
		var w := UiTheme.text_width(self, t, UiTheme.BODY) + 36.0
		out.append(Rect2(x, 0, w, H))
		x += w + GAP
	return out


func _labels() -> Array:
	return range(_ids.size()).map(func(i: int) -> String: return _names[i] + (" •" if _ids[i] == _here else ""))


func _fit(x: float) -> float:
	return clampf(x, 0.0, maxf(0.0, _rects()[-1].end.x - size.x))


func _draw() -> void:
	var font := get_theme_default_font()
	var text: Array = ["Here"] + _labels()
	var r := _rects()
	for i in r.size():
		var b := Rect2(r[i].position - Vector2(_x, 0), r[i].size)
		if b.end.x < 0.0 or b.position.x > size.x:
			continue
		var on := i > 0 and _ids[i - 1] == _on
		draw_style_box(UiTheme.box(UiTheme.WELL_PICKED if on else UiTheme.BUTTON, UiTheme.BONE if on else UiTheme.IRON), b)
		draw_string(font, b.position + Vector2(18, H / 2.0 + 8.0), text[i], HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY,
			Color.WHITE if on else UiTheme.INK if i == 0 else UiTheme.DIM)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed and _finger == -1:
			_finger = e.index
			_from = e.position
			_x0 = _x
			_slid = false
		elif not e.pressed and e.index == _finger:
			_finger = -1
			if _slid:
				return
			var r := _rects()
			for i in r.size():
				if r[i].has_point(e.position + Vector2(_x, 0)):
					picked.emit("" if i == 0 else _ids[i - 1])
	elif e is InputEventScreenDrag and e.index == _finger:
		accept_event()
		if _slid or absf(e.position.x - _from.x) > SLOP:
			_slid = true
			_x = _fit(_x0 - (e.position.x - _from.x))
			queue_redraw()
