class_name BossPicker
extends Control
## Dev menu → Bosses: a plain list; tapping one takes you there, levelled, geared and at full health (rules/dev_tools.gd).
## A tap anywhere outside it closes it. Longer than the screen, it scrolls under a finger.

signal picked(type: StringName)

const ROW := Vector2(420, 88)
const GAP := 10.0
const HEAD := 62.0
const DRAG := 14.0                    # a finger that moved this far was scrolling, not picking

var _box := Rect2()
var _list := Control.new()            # clips the rows
var _scroll := 0.0
var _from := Vector2.INF              # where the finger came down
var _from_scroll := 0.0
var _finger := -1
var _down := -1                       # the row under it


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP           # nothing under it hears a tap while it's open
	_list.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_list.clip_contents = true
	_list.draw.connect(_draw_rows)
	add_child(_list)


func open() -> void:
	_scroll = 0.0
	_let_go()
	visible = true


## page: the HUD page's size (720 wide).
func layout(page: Vector2) -> void:
	size = page
	var h := minf(_full() + HEAD + GAP, page.y - 60.0)
	_box = Rect2((page - Vector2(ROW.x + GAP * 2.0, h)) / 2.0, Vector2(ROW.x + GAP * 2.0, h))
	_list.position = _box.position + Vector2(GAP, HEAD)
	_list.size = Vector2(ROW.x, h - HEAD - GAP)
	queue_redraw()


static func _full() -> float:
	return DevTools.BOSSES.size() * (ROW.y + GAP) - GAP


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.45))
	draw_style_box(UiTheme.box(UiTheme.PANEL, UiTheme.IRON, UiTheme.EDGE), _box)
	var font := get_theme_default_font()
	draw_string(font, _box.position + Vector2(GAP + 6.0, 42), "Go to a boss", HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.HEAD, UiTheme.INK)


func _draw_rows() -> void:
	var font := _list.get_theme_default_font()
	for i in DevTools.BOSSES.size():
		var r := Rect2(Vector2(0, i * (ROW.y + GAP) - _scroll), ROW)
		_list.draw_style_box(UiTheme.box(UiTheme.BUTTON_DOWN if i == _down else UiTheme.BUTTON, UiTheme.IRON), r)
		_list.draw_string(font, r.position + Vector2(20, 55), DevTools.BOSSES.values()[i].name, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.HEAD, UiTheme.INK)


func _row_at(p: Vector2) -> int:
	if not Rect2(_list.position, _list.size).has_point(p):
		return -1
	var y := p.y - _list.position.y + _scroll
	var i := int(y / (ROW.y + GAP))
	return i if i < DevTools.BOSSES.size() and y - i * (ROW.y + GAP) <= ROW.y else -1


func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		accept_event()
		if e.pressed and _finger < 0:
			_finger = e.index
			_from = e.position
			_from_scroll = _scroll
			_down = _row_at(e.position)
		elif not e.pressed and e.index == _finger:
			var row := _down if _down == _row_at(e.position) else -1
			var outside := not _box.has_point(_from)
			_let_go()
			if row >= 0:
				visible = false
				picked.emit(DevTools.BOSSES.keys()[row])
			elif outside:
				visible = false
		_list.queue_redraw()
	elif e is InputEventScreenDrag and e.index == _finger:
		accept_event()
		if absf(e.position.y - _from.y) > DRAG:
			_down = -1
			_scroll = clampf(_from_scroll + _from.y - e.position.y, 0.0, maxf(0.0, _full() - _list.size.y))
		_list.queue_redraw()


func _let_go() -> void:
	_finger = -1
	_from = Vector2.INF
	_down = -1
