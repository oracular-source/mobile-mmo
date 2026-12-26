class_name FxRow
extends Control
## The effect icons under a top frame (js/frames.js fxRow): what hurts first with a red edge, seconds in the corner, blinking red
## for the last three. One row (Settings: two), then a "+N" that shows them all; tap again to fold. Tap an icon for its name.
## Only the icons themselves take a touch. Give it a new list a few times a second; it draws again only when that looks different.

const ICON := 34.0                       # the web's 18 css px
const STEP := 41.0
const PER_ROW := 8
const NUM := 17
const TIP_S := 1.5
const LAST_S := 3.0

var rows := 1                            # how many it takes up right now: what is under it moves down (one is always kept free)
var _items: Array[Dictionary] = []
var _more := 0
var _all := false                        # "+N" was tapped
var _drawn := []
var _tip := Label.new()
var _tip_t := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	size = Vector2(STEP * PER_ROW, ICON)
	_tip.add_theme_font_size_override(&"font_size", UiTheme.SMALL)
	_tip.add_theme_color_override(&"font_color", UiTheme.INK)
	var b := UiTheme.box(Color(0.067, 0.067, 0.082, 0.96), UiTheme.IRON).duplicate() as StyleBoxFlat
	b.content_margin_left = 9
	b.content_margin_right = 9
	b.content_margin_top = 3
	b.content_margin_bottom = 3
	_tip.add_theme_stylebox_override(&"normal", b)
	_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip.visible = false
	_tip.z_index = 5
	add_child(_tip)


func show_list(items: Array[Dictionary], most_rows: int) -> void:
	var most := PER_ROW * most_rows
	_more = 0
	if items.size() <= most:
		_all = false
	elif not _all:
		_more = items.size() - most + 1
		items = items.slice(0, most - 1)
	_items = items
	var look := [_more]
	for q in items:
		var blink: bool = q.t > 0.0 and q.t <= LAST_S and fposmod(q.t, 0.5) < 0.25
		look.append_array([q.k, q.stack, q.oth, _time(q.t), blink])
	if look == _drawn:
		return
	_drawn = look
	rows = maxi(1, ceili(_count() / float(PER_ROW)))
	size.y = rows * STEP - STEP + ICON
	queue_redraw()


func _count() -> int:
	return _items.size() + int(_more > 0)


static func _time(t: float) -> String:
	return "" if t <= 0.0 else "%dm" % ceili(t / 60.0) if t >= 60.0 else "%ds" % ceili(t)


func _box(i: int) -> Rect2:
	@warning_ignore("integer_division")
	return Rect2(i % PER_ROW * STEP, i / PER_ROW * STEP, ICON, ICON)


## Which icon is under a spot (own px), -1 = none.
func _at(p: Vector2) -> int:
	for i in _count():
		if _box(i).grow((STEP - ICON) / 2.0).has_point(p):
			return i
	return -1


func _has_point(p: Vector2) -> bool:
	return _at(p) >= 0


func covers(page_pos: Vector2) -> bool:
	return is_visible_in_tree() and _at(page_pos - position) >= 0


func _draw() -> void:
	var font := get_theme_default_font()
	for i in _items.size():
		var q := _items[i]
		var r := _box(i)
		var a := 0.55 if q.oth else 1.0
		if q.deb:
			draw_rect(r.grow(2.0), Color(Color("#3a0d0a"), a))
		draw_rect(r, Color(Color("#d0463a") if q.deb else Color("#6a6a72"), a))
		draw_rect(r.grow(-2.0), Color(Color("#111114"), a))
		if not UiIcons.draw(self, q.icon, q.col, r.get_center(), 30.0, Color(1, 1, 1, a)):
			draw_rect(r.grow(-8.0), Color(q.col, a))
		if q.stack != "":
			_num(font, q.stack, r.position + Vector2(2, 12), 14, Color.WHITE)
		var n := _time(q.t)
		if n != "":
			var w := font.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, NUM).x
			var red: bool = q.t <= LAST_S and fposmod(q.t, 0.5) < 0.25
			_num(font, n, Vector2(r.end.x + 1.0 - w, r.end.y + 1.0), NUM, UnitFrame.LOW if red else Color.WHITE)
	if _more > 0:
		var r := _box(_items.size())
		draw_rect(r, Color("#6a6a72"))
		draw_rect(r.grow(-2.0), Color("#111114"))
		var t := "+%d" % _more
		var w := font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.SMALL).x
		draw_string(font, Vector2(r.get_center().x - w / 2.0, r.get_center().y + 7.0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.SMALL, UiTheme.INK)


func _num(font: Font, t: String, at: Vector2, px: int, col: Color) -> void:
	draw_string_outline(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color.BLACK)
	draw_string(font, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)


func _process(delta: float) -> void:
	if _tip_t > 0.0:
		_tip_t -= delta
		_tip.visible = _tip_t > 0.0


func _gui_input(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	accept_event()
	var i := _at(e.position)
	if not e.pressed or i < 0:
		return
	if _more > 0 and i == _items.size():
		_all = true
		_drawn = []
		return
	if _all:
		_all = false
		_drawn = []
	_tip.text = _items[i].name
	_tip.reset_size()
	var page := get_parent_control().size.x
	_tip.position = Vector2(clampf(_box(i).position.x, 4.0 - position.x, maxf(4.0 - position.x, page - position.x - _tip.get_minimum_size().x - 4.0)), _box(i).end.y + 6.0)
	_tip_t = TIP_S
	_tip.visible = true


func forget() -> void:
	_all = false
	_tip_t = 0.0
	_tip.visible = false
