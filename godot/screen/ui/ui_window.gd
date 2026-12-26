class_name UiWindow
extends Control
## What every window has in common, so a window's own file is only about what's in it: the iron plate standing on the bottom of
## the page, a title with Close and a Back arrow, a body that scrolls, one warm-up draw behind the veil, closing on a tap
## outside, and the signals hud_windows.gd wants. To make one: extend it, set `title` / `panel_h` in _build(), and write
##   _build()      once: anything that isn't the scrolling page
##   _fill(top)    write the page (UiPage); called when it opens and after `stale()`, never every frame. top: it just opened
##   _watch(d)     each frame while open (walked away from the banker?); usually nothing
## hud.gd: windows.add(&"bank", bank); covers(), layout(), warm(), set_me() work by themselves.

signal opened
signal closed
@warning_ignore("unused_signal")
signal picked(name: StringName)

const SIDE := 22.0
const HEAD := 92.0
const BTN := 82.0

var state: GameState
var me := -1
var settings: GameSettings
var title := "":
	set(v):
		title = v
		if _title:
			_title.text = v
var panel_w := 697.0                     # web: 6 px free on each side, at most 440
var panel_h := 640.0                     # as tall as it may be (web: 47% of the screen); layout() keeps it on the page
var floor_y := 11.0                      # page px kept free under it
var fits := false                        # shrink to what's in it instead of always standing panel_h tall
var scroll := UiScroll.new()
var _panel := Control.new()
var _title: Label
var _shut := UiTheme.TouchButton.new()
var _back := UiTheme.TouchButton.new()
var _back_to := Callable()
var _warming := false
var _stale := false
var _outside := OutsideTap.new()
var _top_h := HEAD                       # where the scrolling part starts: more when a window has tabs up there


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(_draw_panel)
	add_child(_panel)
	_title = UiTheme.label(_panel, UiTheme.TITLE, UiTheme.INK)
	_title.text = title
	_shut.mark = &"x"
	_shut.size = Vector2(BTN, BTN)
	_shut.pressed.connect(close)
	_panel.add_child(_shut)
	_back.mark = &"back"
	_back.size = Vector2(BTN, BTN)
	_back.pressed.connect(func() -> void: _back_to.call())
	_panel.add_child(_back)
	_panel.add_child(scroll)
	_build()
	back_to(Callable())
	s.events.listen(func(kind: StringName, d: Dictionary) -> void:
		if d.get("player", -1) == me and is_open():
			_heard(kind, d))


func _build() -> void:
	pass


func _fill(_top: bool) -> void:
	pass


func _watch(_delta: float) -> void:
	pass


## An event about you while it's open. Most windows just say `stale()` for the kinds that change them.
func _heard(kind: StringName, _d: Dictionary) -> void:
	if kind == &"died":
		close()


## Shows a Back arrow that does this (the Menu's pages, a window opened from the Menu); an empty Callable hides it.
func back_to(where: Callable) -> void:
	_back_to = where
	_back.visible = where.is_valid()
	_heads()


func _heads() -> void:
	if _title:
		_back.position = Vector2(SIDE - 8, 8)
		_title.position = Vector2(SIDE + (BTN + 8 if _back.visible else 0.0), 27)
		_shut.position = Vector2(panel_w - BTN - 10, 8)


func layout(page_size: Vector2) -> void:
	size = page_size
	_heads()
	var room := minf(panel_h, page_size.y - floor_y - 8.0)
	scroll.position = Vector2(SIDE, _top_h)
	scroll.size = Vector2(panel_w - SIDE - 12.0, room - _top_h - 14.0)
	if is_open():
		_fill(false)
	_stand(room)


func _stand(room: float) -> void:
	var h := minf(room, _top_h + scroll.tall + 14.0) if fits else room
	if fits:
		scroll.size.y = h - _top_h - 14.0
	_panel.size = Vector2(panel_w, h)
	_panel.position = Vector2(roundf((size.x - panel_w) / 2.0), size.y - floor_y - h)
	_panel.queue_redraw()


## Something in it changed: written again before the next frame, once however often this is said.
func stale() -> void:
	if is_open() and not _stale:
		_stale = true
		_again.call_deferred()


func _again() -> void:
	_stale = false
	if is_open():
		_fill(false)
		if fits:
			layout(size)


func open() -> void:
	_end_warm()
	if is_open():
		_fill(true)
		return
	_panel.visible = true
	_fill(true)
	layout(size)
	opened.emit()


func close() -> void:
	if is_open():
		_panel.visible = false
		_outside.forget()
		back_to(Callable())
		closed.emit()


func is_open() -> bool:
	return _panel.visible and not _warming


func covers(p: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(p)


func set_me(id: int) -> void:
	me = id


## Draws it once, nearly invisible, so the first real opening costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_panel.visible = true
	_fill(true)
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	_end_warm()


func _end_warm() -> void:
	if _warming:
		_warming = false
		_panel.visible = false
		UiTheme.ghost(self, false)


func _process(delta: float) -> void:
	if is_open():
		_watch(delta)


## A quick tap on the world closes it; steering leaves it open.
func _unhandled_input(e: InputEvent) -> void:
	if is_open() and e is InputEventScreenTouch:
		var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if _outside.heard(e, at, covers(at)):
			close()


func _draw_panel() -> void:
	UiTheme.draw_panel(_panel)
	_panel.draw_line(Vector2(SIDE, HEAD - 6), Vector2(panel_w - SIDE, HEAD - 6), UiTheme.IRON_DIM, 2.0)
