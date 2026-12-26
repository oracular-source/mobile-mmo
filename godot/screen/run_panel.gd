class_name RunPanel
extends Control
## The end of a dungeon run, asked when you step on the way out (js/world.js finishRun): how long it took, kills, XP, what you
## found, and whether to go. The game doesn't stop for it: it sits under the bars like the summon question and goes away when you
## stay, walk off (DungeonRun.ASK_REACH), die or leave. Stepping on the stairs again asks again.

signal leave_pressed

const PANEL_W := 525.0                   # css #promptUI: 280 wide
const SIDE := 19.0
const TOP := Minimap.AT_Y + Minimap.SIZE.y + 6.0   # page px: under the minimap
const BUTTON_H := 82.0
const GAP := 11.0

var state: GameState
var me := -1
var _panel := Control.new()
var _title: Label
var _tally: Label
var _loot: Label
var _leave: UiTheme.TouchButton
var _stay: UiTheme.TouchButton
var _asked_at := Vector2.ZERO
var _warming := false


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_title = UiTheme.label(_panel, 24, UiTheme.INK, true)
	_tally = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
	_loot = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
	for l: Label in [_title, _tally, _loot]:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_leave = _button("Leave", true)
	_stay = _button("Stay", false)
	_leave.pressed.connect(func() -> void:
		close()
		leave_pressed.emit())
	_stay.pressed.connect(close)
	s.events.listen(_on_event)


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - PANEL_W) / 2.0), Pc.NOTE_Y + 220.0 if Pc.on else TOP)


func covers(page_pos: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(page_pos)


func is_open() -> bool:
	return _panel.visible and not _warming


func close() -> void:
	if not _warming:
		_panel.visible = false


## Draws it once, nearly invisible, so the real one costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	for l: Label in [_title, _tally, _loot]:
		l.text = UiTheme.LETTERS
	_fit()
	_panel.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	UiTheme.ghost(self, false)


func _ask(d: Dictionary) -> void:
	if _warming:
		_end_warm()
	_title.text = state.map.display_name + " complete"
	_tally.text = "Time %s  ·  %d kill%s  ·  %d XP" % [RoomWords.clock(d.secs), d.kills, "" if d.kills == 1 else "s", d.xp]
	_loot.text = "Gear found: %s." % (", ".join(d.loot) if not d.loot.is_empty() else "none this run")
	_asked_at = state.player(me).pos()
	_fit()
	_panel.visible = true


func _process(_delta: float) -> void:
	if is_open() and state.player(me) and state.player(me).pos().distance_to(_asked_at) > DungeonRun.ASK_REACH:
		close()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"run_done":
		_ask(d)
	elif kind == &"died" or kind == &"area_changed":
		close()


func _button(text: String, main: bool) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.main = main
	b.text = text
	b.font_size = 26
	b.size = Vector2((PANEL_W - SIDE * 2 - GAP) / 2.0, BUTTON_H)
	_panel.add_child(b)
	return b


func _fit() -> void:
	var y := UiTheme.stack([_title, _tally, _loot], Vector2(SIDE, 14), PANEL_W - SIDE * 2, 4) + 10
	_leave.position = Vector2(SIDE, y)
	_stay.position = Vector2(SIDE + _leave.size.x + GAP, y)
	_panel.size = Vector2(PANEL_W, y + BUTTON_H + SIDE)
	_panel.queue_redraw()
