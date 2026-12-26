class_name BankWindow
extends Control
## The banker's window (js/ui.js renderChar, tab bank): the vault's 24 squares, shared by every character on this phone, above
## your own 16. One tap moves a thing across. Same shape as the bag window; reads PlayerModel only, redrawn on events.

signal opened
signal closed
signal picked(name: StringName)           # here for the same shape as the other windows; nothing stays picked in a bank
signal service_pressed(what: StringName, square: int, slot: StringName)   # Intent.service

const NAME := &"bank"
const COLS := 8
const CELL := 78.0
const GAP := 4.0
const PITCH := CELL + GAP
const WIDTH := 698.0                      # as wide as the action bar, so the bag button behind it is covered
const HEAD_H := 92.0
const LABEL_H := 40.0

var state: GameState
var me := -1
var _panel := Control.new()
var _grid := BagWindow.Grid.new()
var _title: Label
var _hint: Label
var _bags: Label
var _shut := UiTheme.TouchButton.new()
var _here := false
var _why := ""                            # why the last tap did nothing
var _stale := false
var _warming := false
var _moved := 0                           # ms of the last tap that moved something: a double tap must not send two things
var _moved_square := -1
var _outside := OutsideTap.new()


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	var wide := COLS * PITCH - GAP
	var side := (WIDTH - wide) / 2.0
	var bank_h := ceilf(float(Bags.BANK_SIZE) / COLS) * PITCH
	for i in Bags.BANK_SIZE:
		_grid.rects.append(Rect2(Vector2(i % COLS, i / COLS) * PITCH, Vector2(CELL, CELL)))
	for i in Bags.SIZE:
		_grid.rects.append(Rect2(Vector2(i % COLS, i / COLS) * PITCH + Vector2(0, bank_h + LABEL_H), Vector2(CELL, CELL)))
	_grid.position = Vector2(side, HEAD_H)
	_grid.size = Vector2(wide, _grid.rects[-1].end.y)
	_grid.tapped.connect(_tap)
	_panel.add_child(_grid)
	_panel.size = Vector2(WIDTH, _grid.position.y + _grid.size.y + UiTheme.PAD)
	_title = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_title.position = Vector2(side + 2, 14)
	_hint = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	_hint.position = Vector2(side + 2, 50)
	_bags = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK)
	_bags.position = Vector2(side + 2, HEAD_H + bank_h + 2)
	_shut.text = "Close"
	_shut.size = Vector2(130, 80)
	_shut.position = Vector2(WIDTH - 130 - 8, 6)
	_shut.pressed.connect(close)
	_panel.add_child(_shut)
	set_process(false)
	s.events.listen(_on_event)


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - WIDTH) / 2.0), page_size.y - BagWindow.FLOOR - _panel.size.y)
	_grid.queue_redraw()


func open() -> void:
	if _warming:
		_end_warm()
	_why = ""
	if is_open():
		_refresh()
		return
	_panel.visible = true
	_refresh()
	set_process(true)
	opened.emit()


func close() -> void:
	if not is_open():
		return
	_panel.visible = false
	_outside.forget()
	set_process(false)
	closed.emit()


func is_open() -> bool:
	return _panel.visible and not _warming


func covers(page_pos: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(page_pos)


func top() -> float:
	return _panel.position.y


## Where to tap (page px), for the tour's glow: close, bank:<item id>, bag:<item id>. Empty = not on screen.
func spot(what: StringName) -> Rect2:
	if not is_open():
		return Rect2()
	if what == &"close":
		return Rect2(_panel.position + _shut.position, _shut.size)
	var parts := String(what).split(":")
	for i in _grid.items.size():
		if parts.size() == 2 and _grid.items[i].get("id", &"") == StringName(parts[1]) and (i < Bags.BANK_SIZE) == (parts[0] == "bank"):
			return Rect2(_panel.position + _grid.position + _grid.rects[i].position, _grid.rects[i].size)
	return Rect2()


## Draws it once, nearly invisible, so the first real opening costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	for l: Label in [_title, _hint, _bags]:
		l.text = UiTheme.LETTERS
	_panel.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	UiTheme.ghost(self, false)


func _unhandled_input(e: InputEvent) -> void:
	if is_open() and e is InputEventScreenTouch:
		var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if _outside.heard(e, at, covers(at)):
			close()


## You walked away from the banker, or back.
func _process(_delta: float) -> void:
	var p := state.player(me)
	if p and Services.at_bank(state, p) != _here:
		_why = ""
		_refresh()


func _tap(i: int) -> void:
	if _grid.items[i].is_empty() or not _here:
		return
	if i == _moved_square and Time.get_ticks_msec() - _moved < BagWindow.TWICE_MS:
		return
	_moved = Time.get_ticks_msec()
	_moved_square = i
	_why = ""
	if i < Bags.BANK_SIZE:
		service_pressed.emit(&"bank_out", i, &"")
	else:
		service_pressed.emit(&"bank_in", i - Bags.BANK_SIZE, &"")


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me or not is_open():
		return
	match kind:
		&"bags_changed", &"town_changed":
			if not _stale:                         # one redraw for a burst of changes
				_stale = true
				_refresh.call_deferred()
		&"service_refused":
			_why = TownWords.refused(d)
			_refresh()
		&"died", &"area_changed":
			close()


func _refresh() -> void:
	_stale = false
	var p := state.player(me)
	if p == null or not is_open():
		return
	_here = Services.at_bank(state, p)
	_grid.items.clear()
	_grid.marks.clear()
	_grid.stars = p.keep
	for b in p.bank + p.bags:
		_grid.items.append(b)
		_grid.marks.append("")
	_title.text = "Bank  %d/%d" % [_used(p.bank), Bags.BANK_SIZE]
	_bags.text = "Your bags  %d/%d" % [_used(p.bags), Bags.SIZE]
	_hint.text = _why if _why != "" else "Tap to move items" if _here else "Visit the banker in Town 1"
	_hint.add_theme_color_override("font_color", UiTheme.WARN if _why != "" else UiTheme.DIM)
	_grid.queue_redraw()


static func _used(squares: Array[Dictionary]) -> int:
	return squares.filter(func(b: Dictionary) -> bool: return not b.is_empty()).size()
