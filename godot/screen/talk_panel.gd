class_name TalkPanel
extends Control
## What a townsperson is saying: portrait, name, the line, and "Tap to go on" or up to a few buttons (js/talk.js). It never
## stops the game: only a touch on the panel itself is taken, and a second finger works while the thumb steers. Which line is
## on and when it ends is the rules' business (town/talk.gd); this shows it and says what was tapped. hud_windows.gd
## places it (under the bars, clear of an open window) and moves the other top panels under it.

signal tapped                            # on the panel: next line
signal picked(button: int)

const TOP := 220.0                       # page px: under your frame, effects and quest line; a pet lowers it (`top`)
const SIDE := 8.0
const FRAME := 98.0                      # the portrait's square, edge included
const PAD := 11.0
const BUTTON_H := 80.0
const FACE := 15.0                       # the portrait is 15 x 15 game pixels
const FOLK := "res://assets/folk/folk.json"

var state: GameState
var me := -1
var top := TOP
var _narrow := false                     # the minimap is up there too: it takes the space left of it
var _panel := Control.new()
var _name: Label
var _text: Label
var _hint: Label
var _buttons: Array[UiTheme.TouchButton] = []
var _kind := &""
var _down := -1                          # the finger that landed on the panel
var _warming := false
var _slant := FontVariation.new()        # things they do, not say
var _faces := {}                         # kind -> Rect2 on the sheet
var _sheet: Texture2D


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FOLK))
	_sheet = load(FOLK.get_base_dir().path_join(d.sheet))
	for k: String in d.kinds:
		var r: Array = d.kinds[k].por
		_faces[StringName(k)] = Rect2(r[0], r[1], r[2], r[3])
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(_draw_panel)
	_panel.gui_input.connect(_touched)
	add_child(_panel)
	_name = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.FRESH)
	_text = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
	_hint = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	_hint.text = "Tap to go on"
	_slant.base_font = get_theme_default_font()
	_slant.variation_transform = Transform2D(Vector2(1, 0.2), Vector2(0, 1), Vector2.ZERO)
	s.events.listen(func(kind: StringName, e: Dictionary) -> void:
		if kind in [&"talk_line", &"talk_closed"] and e.player == me:
			refresh())


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.size.x = Pc.TALK_W if Pc.on else page_size.x - SIDE - (Minimap.SIZE.x + Minimap.RIGHT * 2 if _narrow else SIDE)
	_panel.position.x = Pc.EDGE if Pc.on else SIDE
	if _panel.visible:
		_fit()


func covers(page_pos: Vector2) -> bool:
	return is_open() and box().has_point(page_pos)


func is_open() -> bool:
	return _panel.visible and not _warming


## Where it is, page px.
func box() -> Rect2:
	return Rect2(_panel.position, _panel.size)


## Left of the minimap, or the full width when that has stepped aside (hud_windows.gd).
func beside_map(on: bool) -> void:
	if on != _narrow:
		_narrow = on
		layout(size)


func place(y: float) -> void:
	_panel.position.y = roundf(y)


## Another character is you now: show their talk, if any.
func set_me(id: int) -> void:
	me = id
	refresh()


## The line that's on, from the state.
func refresh() -> void:
	if _warming:
		_end_warm()
	var p := state.player(me)
	if p == null or not Talk.is_open(p):
		_panel.visible = false
		_down = -1
		return
	var l := Talk.line(p)
	_kind = (l.who as FolkModel).kind if l.who is FolkModel else StringName(l.who)
	_name.text = TownData.folk(_kind).get("name", "")
	_say(l.text, l.get("act", false), Talk.hints_tap(p), Talk.buttons(p))
	if not _panel.visible:
		place(top)
	_panel.visible = true


func _say(text: String, act: bool, hint: bool, buttons: Array) -> void:
	_text.text = Pc.words(text)
	_hint.text = Pc.words("Tap to go on")
	if act:
		_text.add_theme_font_override("font", _slant)
	else:
		_text.remove_theme_font_override("font")
	_hint.visible = hint
	while _buttons.size() < buttons.size():
		var b := UiTheme.TouchButton.new()
		b.font_size = UiTheme.HEAD
		b.pressed.connect(picked.emit.bind(_buttons.size()))
		_panel.add_child(b)
		_buttons.append(b)
	for i in _buttons.size():
		_buttons[i].visible = i < buttons.size()
		if i < buttons.size():
			_buttons[i].text = buttons[i]
	_fit()


func _fit() -> void:
	var x := PAD + FRAME + 13.0
	var w := _panel.size.x - x - PAD - 4.0
	var y := UiTheme.stack([_name, _text], Vector2(x, 7), w, 1)
	if _hint.visible:
		_hint.position = Vector2(x + w - UiTheme.text_width(self, _hint.text, UiTheme.SMALL), y - 2)
		y += 26
	var shown := _buttons.filter(func(b: UiTheme.TouchButton) -> bool: return b.visible)
	if not shown.is_empty():
		y += 9
		var bw := (w - UiTheme.PAD * (shown.size() - 1)) / shown.size()
		for i in shown.size():
			shown[i].position = Vector2(x + i * (bw + UiTheme.PAD), y)
			shown[i].size = Vector2(bw, BUTTON_H)
		y += BUTTON_H + 3
	_panel.size.y = maxf(y + 8, FRAME + PAD * 2)
	_panel.queue_redraw()


func _draw_panel() -> void:
	UiTheme.draw_panel(_panel)
	var r := Rect2(PAD, PAD, FRAME, FRAME)
	_panel.draw_rect(r, UiTheme.COPPER)
	_panel.draw_rect(r.grow(-3), UiTheme.WELL_FULL)
	if not _faces.has(_kind):
		return
	# A whole number of screen pixels per game pixel, starting on a whole one (as UiTheme.draw_icon).
	var to_screen := _panel.get_global_transform_with_canvas()
	var s := maxf(0.01, to_screen.get_scale().x)
	var side := FACE * maxf(1.0, floorf((FRAME - 6.0) * s / FACE + 0.01)) / s
	var at := to_screen.affine_inverse() * (to_screen * (r.get_center() - Vector2.ONE * side / 2.0)).round()
	_panel.draw_texture_rect_region(_sheet, Rect2(at, Vector2.ONE * side), _faces[_kind])


## A real touch, any finger (a mouse counts as one). The buttons take their own.
func _touched(e: InputEvent) -> void:
	if not e is InputEventScreenTouch:
		return
	_panel.accept_event()
	if e.pressed:
		_down = e.index
	elif e.index == _down:
		_down = -1
		if Rect2(Vector2.ZERO, _panel.size).has_point(e.position):
			tapped.emit()


## Draws it once, nearly invisible, so the first line said costs nothing (see DeathPanel.warm).
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_kind = &"wizard"
	_name.text = UiTheme.LETTERS
	for act: bool in [true, false]:
		_say(UiTheme.LETTERS + "?!;\"", act, true, ["A", "B"])
		_panel.visible = true
		for i in UiTheme.WARM_FRAMES:
			await get_tree().process_frame
		if not _warming:                     # somebody spoke in the meantime
			return
	_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	UiTheme.ghost(self, false)
