class_name UiRows
extends Control
## A small table of words: a label, and beside it text that wraps, with a thin line between rows (the web's .scrows on the
## spell card). With points() it is a list with dots instead; there a row's third entry is the few words it starts with,
## written white. Drawn as one piece; say `fit(width)` and read size.y.

const GAP_X := 15.0

var font_size := 22
var gap := 12.0                          # room between rows
var ink := Color.WHITE
var label_ink := Color("#d6d6d6")
var _rows: Array = []                    # [label, text] or ["•", text, first words]
var _lined := true
var _label_w := 0.0
var _tall: PackedFloat32Array = []


func _init(rows: Array = []) -> void:
	_rows = rows.map(func(r: Array) -> Array: return r.map(func(t: String) -> String: return Pc.words(t)))
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## texts: words, or [first words, the rest].
static func points(texts: Array, color: Color) -> UiRows:
	var r := UiRows.new(texts.map(func(t: Variant) -> Array: return ["•", t[0] + " " + t[1], t[0]] if t is Array else ["•", t]))
	r._lined = false
	r._label_w = 18.0
	r.gap = 8.0
	r.ink = color
	r.label_ink = color
	return r


func fit(width: float) -> UiRows:
	var font := get_theme_default_font()
	if _lined:
		_label_w = 0.0
		for r: Array in _rows:
			_label_w = maxf(_label_w, minf(width * 0.45, _wide(font, r[0])))
	_tall.clear()
	var y := 0.0
	for r: Array in _rows:
		var h := maxf(_high(font, r[1], width - _label_w - GAP_X), _high(font, r[0], _label_w + 1.0) if _lined else 0.0) + gap
		_tall.append(h)
		y += h
	size = Vector2(width, y)
	queue_redraw()
	return self


func _wide(font: Font, t: String) -> float:
	return ceilf(font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x) + 1.0


func _high(font: Font, t: String, w: float) -> float:
	return font.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, w, font_size).y


func _draw() -> void:
	var font := get_theme_default_font()
	var x := _label_w + GAP_X
	var y := 0.0
	for i in _rows.size():
		var r: Array = _rows[i]
		var base := y + (gap / 2.0 if _lined else 0.0) + font.get_ascent(font_size)
		draw_multiline_string(font, Vector2(0, base), r[0], HORIZONTAL_ALIGNMENT_LEFT, _label_w + 1.0, font_size, -1, label_ink)
		draw_multiline_string(font, Vector2(x, base), r[1], HORIZONTAL_ALIGNMENT_LEFT, size.x - x, font_size, -1, ink)
		if r.size() > 2:                 # always on the first line, so it lies exactly on what is already there
			draw_string(font, Vector2(x, base), r[2], HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color.WHITE)
		y += _tall[i]
		if _lined and i < _rows.size() - 1:
			draw_line(Vector2(x, y - 1), Vector2(size.x, y - 1), UiTheme.IRON, 2.0)
