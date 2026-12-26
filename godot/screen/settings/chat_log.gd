class_name ChatLog
extends Control
## The Chat log (the sword's row; js/ui.js Log panel, css/corner.css #logpanel): everything said lately, All / Fight / Loot. Not a
## window that takes over: the game goes on, you can walk and fight with it open, other windows open under it, and only its x
## closes it. Scrolled up it holds still and counts what's new. Only the lines in sight are drawn.

const AT := Vector2(11, 216)
const SIZE := Vector2(698, 487)
const HEAD := 95.0
const PAD := 14.0
const FONT := 24
const GAP := 2.0
const NEAR := 45.0                        # this close to the end counts as at the end

var chat: Chat
var _tabs := UiSeg.new([[&"all", "All"], [&"fight", "Fight"], [&"loot", "Loot"]], &"all")
var _shut := UiTheme.TouchButton.new()
var _jump := UiTheme.TouchButton.new()
var _scroll := UiScroll.new()
var _page := Control.new()                # the lines themselves, drawn by hand
var _list: Array[Chat.Line] = []          # what the tab lets through
var _y := PackedFloat32Array()            # where each starts, and at the end how tall it all is
var _new := 0
var _drawn_at := -1.0


func setup(c: Chat) -> void:
	chat = c
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP
	size = SIZE
	position = AT
	_tabs.position = Vector2(14, 13)
	_tabs.size = Vector2(350, 72)
	_tabs.picked.connect(func(v: Variant) -> void:
		_tabs.turn_on(v)
		_read())
	add_child(_tabs)
	_shut.mark = &"x"
	_shut.position = Vector2(size.x - 98 - 13, 13)
	_shut.size = Vector2(98, 72)
	_shut.pressed.connect(close)
	add_child(_shut)
	_scroll.position = Vector2(PAD, HEAD + 6)
	_scroll.size = Vector2(size.x - PAD - 8, size.y - HEAD - 14)
	add_child(_scroll)
	_page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_page.draw.connect(_draw_lines)
	_scroll.content.add_child(_page)
	_jump.visible = false
	_jump.due = true
	_jump.mark = &"open"
	_jump.pressed.connect(_to_end)
	add_child(_jump)
	chat.added.connect(_added)
	chat.dropped.connect(_dropped)


## top: where it may start (page px): under your frames and the quest line.
func layout(page_size: Vector2, top := AT.y) -> void:
	var was := size
	size = Vector2(637, maxf(420.0, roundf(page_size.y * 0.32))) if Pc.on else SIZE
	position = Vector2(Pc.EDGE, page_size.y - size.y - (Pc.WIN_FLOOR if page_size.x < 1360.0 * UiTheme.CSS else Pc.EDGE)) if Pc.on else Vector2(AT.x, top)
	if size == was:
		return
	_place()
	for l in chat.lines:
		l.tall = 0.0
	if visible:
		_read()


func _place() -> void:
	_shut.position = Vector2(size.x - 98 - 13, 13)
	_scroll.size = Vector2(size.x - PAD - 8, size.y - HEAD - 14)


func toggle() -> void:
	if visible:
		close()
	else:
		open()


func open() -> void:
	visible = true
	_read()


func close() -> void:
	visible = false
	_list = []


func is_open() -> bool:
	return visible


func covers(p: Vector2) -> bool:
	return visible and Rect2(position, size).has_point(p)


func _lets(l: Chat.Line) -> bool:
	return _tabs.value() == &"all" or l.kind == _tabs.value()


func _read() -> void:
	_list = chat.lines.filter(_lets)
	_y = PackedFloat32Array([0.0])
	for l in _list:
		_y.append(_y[-1] + _height(l))
	_to_end()


## Measured once a line, then kept on it.
func _height(l: Chat.Line) -> float:
	if l.tall == 0.0:
		l.tall = get_theme_default_font().get_multiline_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, _width(), FONT).y + GAP
	return l.tall


func _width() -> float:
	return _scroll.size.x - UiScroll.BAR - 8.0


func _fit() -> void:
	_scroll.fit(_y[-1])
	_page.size = Vector2(_scroll.size.x, _y[-1])
	_drawn_at = -1.0


func _to_end() -> void:
	_fit()
	_scroll.to(_y[-1])
	_count(0)


func _count(n: int) -> void:
	_new = n
	_jump.visible = n > 0
	if n > 0:
		_jump.text = "%d new message%s" % [n, "s" if n > 1 else ""]
		_jump.size = Vector2(UiTheme.text_width(self, _jump.text, _jump.font_size) + 84.0, 68)
		_jump.position = Vector2((size.x - _jump.size.x) / 2.0, size.y - 83.0)


func _added(l: Chat.Line) -> void:
	if not visible or not _lets(l):
		return
	var at_end := _scroll.offset() >= _scroll.most() - NEAR
	_list.append(l)
	_y.append(_y[-1] + _height(l))
	if at_end:
		_to_end()
	else:
		_fit()
		_count(_new + 1)


## The oldest lines went: what you are reading stays where it is.
func _dropped(_n: int) -> void:
	if not visible:
		return
	var at_end := _scroll.offset() >= _scroll.most() - NEAR
	var gone := 0
	while gone < _list.size() and not chat.lines.has(_list[gone]):
		gone += 1
	var up := _y[gone]
	_list = _list.slice(gone)
	_y = _y.slice(gone)
	for i in _y.size():
		_y[i] -= up
	_scroll.slip(-up)                        # before it gets shorter, or the end would push it
	_fit()
	if at_end:
		_to_end()


func _process(_d: float) -> void:
	if not visible or _scroll.offset() == _drawn_at:
		return
	_drawn_at = _scroll.offset()
	_page.queue_redraw()
	if _new > 0 and _drawn_at >= _scroll.most() - NEAR:
		_count(0)


func _draw() -> void:
	UiTheme.draw_panel(self)
	draw_line(Vector2(4, HEAD), Vector2(size.x - 4, HEAD), UiTheme.IRON_DIM, 2.0)


func _draw_lines() -> void:
	var font := get_theme_default_font()
	var up := font.get_ascent(FONT)
	if _list.is_empty():
		_page.draw_string(font, Vector2(0, up), "Nothing here yet.", HORIZONTAL_ALIGNMENT_LEFT, -1, FONT, UiTheme.DIM)
		return
	var from := _scroll.offset()
	var i := maxi(0, _y.bsearch(from) - 1)
	while i < _list.size() and _y[i] < from + _scroll.size.y:
		_page.draw_multiline_string(font, Vector2(0, _y[i] + up), _list[i].text, HORIZONTAL_ALIGNMENT_LEFT, _width(), FONT, -1, _list[i].color)
		i += 1


## The plate itself takes a touch, so a tap between the buttons isn't a tap on the world.
func _gui_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		accept_event()
