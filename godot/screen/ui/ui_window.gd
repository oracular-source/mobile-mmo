class_name UiWindow
extends Control
## What every window has in common, so a window's own file is only about what's in it: the iron plate standing on the bottom of
## the page, a title with Close and a Back arrow, a body that scrolls, one warm-up draw behind the veil, closing on a tap
## outside, and the signals hud_windows.gd wants. To make one: extend it, set `title` / `panel_h` in _build(), and write
##   _build()      once: anything that isn't the scrolling page
##   _fill(top)    write the page (UiPage); called when it opens and after `stale()`, never every frame. top: it just opened
##   _watch(d)     each frame while open (walked away from the banker?); usually nothing
## hud.gd: windows.add(&"stable", stable); covers(), layout(), warm(), set_me() work by themselves.

signal opened
signal closed
@warning_ignore("unused_signal")
signal picked(name: StringName)

const SIDE := 22.0
const HEAD := 118.0                      # title, buttons and the line under them (web 46 css px and its gaps)
const RIGHT := 26.0                      # the page ends this far from the edge: the scroll mark stands in it
const HURT_S := 0.35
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
var top_y := 0.0                         # above 0: it reaches from here to the floor instead (the bags); a talk takes its top (starts_at)
var side := SIDE
var line_y := HEAD - 15.0                # the thin line under the title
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
var _start := 0.0                        # a talk pushed its top down to here
var _hurt_t := 0.0                       # seconds its edge stays red after you lost health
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
			if kind == &"hurt":
				_hurt_t = HURT_S
				_panel.queue_redraw()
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
		_back.position = Vector2(SIDE, 13)
		_title.position = Vector2(SIDE + (BTN + 16 if _back.visible else 4.0), 32)
		_shut.position = Vector2(panel_w - BTN - RIGHT + 4.0, 13)


func layout(page_size: Vector2) -> void:
	size = page_size
	_heads()
	var room := _panel_h()
	_place_scroll(room)
	if is_open():
		_fill(false)
	_stand(room)


func _panel_h() -> float:
	if Pc.on:                            # under the minimap, above the spell bar
		return size.y - Pc.WIN_FLOOR - Pc.WIN_Y
	return size.y - floor_y - maxf(top_y, _start) if top_y > 0.0 else minf(panel_h, size.y - floor_y - 8.0)


## A talk stands where a tall window (top_y) began, so it begins lower meanwhile (js/talk.js talkPlace). 0 = nobody talks.
func starts_at(y: float) -> void:
	if _start != y:
		_start = y
		layout(size)


## Where the sliding part stands. A page that keeps something beside or above it (the Menu's Spells) makes room here.
func _place_scroll(room: float) -> void:
	scroll.position = Vector2(side, _top_h)
	scroll.size = Vector2(panel_w - side - minf(side, 12.0), room - _top_h - 14.0)


func _stand(room: float) -> void:
	var h := minf(room, _top_h + scroll.tall + 14.0) if fits else room
	if fits:
		scroll.size.y = h - _top_h - 14.0
	_panel.size = Vector2(panel_w, h)
	_panel.position = Vector2(size.x - panel_w - Pc.EDGE, Pc.WIN_Y) if Pc.on else Vector2(roundf((size.x - panel_w) / 2.0), size.y - floor_y - h)
	_panel.queue_redraw()


## Something in it changed: written again before the next frame, once however often this is said.
func stale() -> void:
	if is_open() and not _stale:
		_stale = true
		_again.call_deferred()


func _again() -> void:
	_stale = false
	if not is_open():
		return
	if fits:
		layout(size)                     # writes it again too
	else:
		_fill(false)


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
	if _hurt_t > 0.0:
		_hurt_t -= delta
		if _hurt_t <= 0.0:
			_panel.queue_redraw()
	if is_open():
		_watch(delta)


## A quick tap on the world closes it; steering leaves it open.
func _unhandled_input(e: InputEvent) -> void:
	if Pc.on:                            # beside it the game goes on: clicks out there are the game's
		return
	if is_open() and e is InputEventScreenTouch:
		var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
		if _outside.heard(e, at, covers(at)):
			close()


func _draw_panel() -> void:
	UiTheme.draw_panel(_panel)
	if _hurt_t > 0.0:                    # something hits you while you read
		_panel.draw_rect(Rect2(Vector2.ZERO, _panel.size).grow(-1.5), Color("#e24b4a"), false, 6.0)
	_panel.draw_line(Vector2(side, line_y), Vector2(panel_w - side, line_y), UiTheme.IRON_DIM, 2.0)
