class_name StableWindow
extends Control
## The stable master's window (js/mount.js horseCard): what a horse costs and what is still missing, the Buy button, the four
## colours as pictures; once it's yours, how it works. He does the talking in the talk panel. Also the words the log, the
## banner and the pop over your head say about horses. Rebuilt only when something in it changed.

signal opened
signal closed
signal picked(name: StringName)          # nothing in here is ever picked; the other windows have it
signal buy_pressed
signal coat_pressed(coat: StringName)
signal auto_pressed(on: bool)

const PANEL_W := 680.0
const SIDE := 22.0
const FLOOR := BagWindow.FLOOR           # above the action bar, where the bags open
const ROW_H := 34.0
const BUTTON_H := 84.0
const COAT := Vector2(153, 124)

var state: GameState
var me := -1
var _panel: Control
var _title: Label
var _rows: Array[Array] = []             # [name, value] labels
var _hint: Label
var _pick: Label
var _coats: Array[CoatButton] = []
var _buy: UiTheme.TouchButton
var _auto: UiTheme.TouchButton
var _warming := false
var _shown: Array = []                   # what it was last built from


## One horse colour: its picture and name, edged when it's yours.
class CoatButton:
	extends UiTheme.TouchButton

	var coat := ""

	func _draw() -> void:
		draw_style_box(UiTheme.box(UiTheme.WELL_PICKED if main else UiTheme.WELL, UiTheme.PICKED if main else UiTheme.IRON, 3 if main else 2), Rect2(Vector2.ZERO, size))
		var to := get_global_transform_with_canvas()          # whole screen pixels, as UiTheme.draw_icon
		var s := maxf(0.01, to.get_scale().x)
		var zoom := maxf(1.0, floorf(130.0 * s / 35.0)) / s
		var at := to.affine_inverse() * (to * Vector2(size.x / 2.0, size.y - 38.0)).round()
		draw_set_transform(at, 0.0, Vector2(zoom, zoom))
		HorsePics.of("back_%s_e" % coat).put(self, Vector2.ZERO, 0)
		draw_set_transform(Vector2.ZERO)
		var w := UiTheme.text_width(self, text, UiTheme.SMALL)
		draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 12.0), text, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.SMALL, UiTheme.INK)


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_title = UiTheme.label(_panel, UiTheme.TITLE, UiTheme.INK)
	_title.text = "Stable master"
	_title.position = Vector2(SIDE, 26)
	var shut := _button("Close", UiTheme.HEAD)
	shut.size = Vector2(130, 80)
	shut.position = Vector2(PANEL_W - 130 - 8, 8)
	shut.pressed.connect(close)
	for i in 4:
		var l := UiTheme.label(_panel, UiTheme.BODY, UiTheme.DIM)
		var v := UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK)
		v.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_rows.append([l, v])
	_hint = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM, true)
	_pick = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	for c: Array in TownData.horse().coats:
		var b := CoatButton.new()
		b.coat = c[0]
		b.text = c[1]
		b.size = COAT
		b.pressed.connect(func() -> void: coat_pressed.emit(StringName(b.coat)))
		_panel.add_child(b)
		_coats.append(b)
	_auto = _button("", UiTheme.BODY)
	_auto.pressed.connect(func() -> void: auto_pressed.emit(not state.player(me).horse.auto))
	_buy = _button("Buy horse", UiTheme.HEAD)
	_buy.pressed.connect(func() -> void:
		if _can_buy(state.player(me)):
			buy_pressed.emit())
	s.events.listen(_on_event)


func _button(text: String, fs: int) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.text = text
	b.font_size = fs
	b.size = Vector2(PANEL_W - SIDE * 2, BUTTON_H)
	_panel.add_child(b)
	return b


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - PANEL_W) / 2.0), page_size.y - FLOOR - _panel.size.y)


func covers(p: Vector2) -> bool:
	return is_open() and Rect2(_panel.position, _panel.size).has_point(p)


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


func open() -> void:
	_end_warm()
	_shown = []
	_refresh()
	_panel.visible = true
	opened.emit()


func close() -> void:
	if is_open():
		_panel.visible = false
		closed.emit()


## Draws it once, nearly invisible, so the first real opening costs nothing (see DeathPanel.warm). Without the horses: their
## picture is only read where there are some.
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_refresh()
	for b in _coats:
		b.visible = HorsePics.tex != null
	_panel.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	_end_warm()


func _end_warm() -> void:
	if _warming:
		_warming = false
		_panel.visible = false
		UiTheme.ghost(self, false)


## You walked off (as far as his talk panel lets you), or something it shows changed. A few comparisons a frame, only while open.
func _process(_delta: float) -> void:
	if not is_open():
		return
	var p := state.player(me)
	var f := Folk.here(state, &"stable")
	if p == null or p.dead or f == null or f.pos().distance_to(p.pos()) > Talk.FAR:
		close()
	else:
		_refresh()


static func _can_buy(p: PlayerModel) -> bool:
	return not p.horse.own and Mounts.iris_down(p) and p.copper >= Mounts.price()


func _refresh() -> void:
	var p := state.player(me)
	if p == null:
		return
	var own: bool = p.horse.own == 1
	var now := [own, p.horse.coat, p.horse.auto, p.copper, Mounts.iris_down(p)]
	if now == _shown:
		return
	_shown = now
	var short := Mounts.price() - p.copper
	var rows := [["Speed", "%sx" % str(Mounts.speed()), UiTheme.INK]]
	if not own:
		rows = [["Speed", "%sx, comes when you call" % str(Mounts.speed()), UiTheme.INK],
			["Price", "%s copper" % _num(Mounts.price()), UiTheme.COPPER],
			["You have", "%s copper%s" % [_num(p.copper), " · %s to go" % _num(short) if short > 0 else ""], UiTheme.WARN if short > 0 else UiTheme.BETTER],
			["Brother Iris", "Dead" if Mounts.iris_down(p) else "Must be killed first", UiTheme.BETTER if Mounts.iris_down(p) else UiTheme.WARN]]
	var y := 94.0
	for i in _rows.size():
		for l: Label in _rows[i]:
			l.visible = i < rows.size()
			l.position = Vector2(SIDE, y)
			l.size = Vector2(PANEL_W - SIDE * 2, ROW_H)
		if i < rows.size():
			_rows[i][0].text = rows[i][0]
			_rows[i][1].text = rows[i][1]
			_rows[i][1].add_theme_color_override("font_color", rows[i][2])
			y += ROW_H
	_hint.text = "Tap Mount (top right) or stay out of fights for %s seconds and you climb on by yourself. A hit, a spell or an attack gets you off." % str(TownData.horse().autoMount) if own else ""
	y = UiTheme.stack([_hint], Vector2(SIDE, y + 4), PANEL_W - SIDE * 2, 10) + 4
	_pick.text = "Which one today?" if own else "Pick one"
	_pick.position = Vector2(SIDE, y)
	y += 32
	for i in _coats.size():
		_coats[i].visible = true
		_coats[i].main = _coats[i].coat == p.horse.coat
		_coats[i].position = Vector2(SIDE + i * (COAT.x + 8), y)
		_coats[i].queue_redraw()
	y += COAT.y + 14
	var b := _auto if own else _buy
	_auto.visible = own
	_auto.text = "Climb on by yourself: %s" % ("On" if p.horse.auto else "Off")
	_buy.visible = not own
	_buy.main = _can_buy(p)
	_buy.modulate.a = 1.0 if _can_buy(p) else 0.45
	b.position = Vector2(SIDE, y)
	_panel.size = Vector2(PANEL_W, y + BUTTON_H + SIDE)
	_panel.queue_redraw()
	layout(size)


static func _num(n: int) -> String:
	var t := str(n)
	for i in range(t.length() - 3, 0, -3):
		t = t.insert(i, ",")
	return t


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"open_window" and d.window == &"stable":
		open()
	elif kind == &"area_changed" or kind == &"died":
		close()


# ---------- What is said about horses ----------

## The log's line for an event, "" = nothing to say.
static func words(kind: StringName, d: Dictionary, p: PlayerModel) -> String:
	match kind:
		&"mounted":
			return "" if d.why == &"auto" else "You whistle, and your horse is there."
		&"dismounted":
			return {&"manual": "You send your horse off. It comes back after your next fight, or tap Mount.",
				&"hit": "The hit knocks you off your horse!"}.get(d.why, "")
		&"mount_refused":
			return "You can't call your horse in a fight." if d.why == &"fight" else "Your horse won't follow you down here."
		&"horse_refused":
			return "The horse costs %d copper; you have %d." % [Mounts.price(), p.copper] if d.why == &"copper" else ""
		&"horse_changed":
			if d.what == &"bought":
				return "You buy your first horse for %d copper! Tap Mount (top right) to ride; a hit knocks you off." % Mounts.price()
			if d.what == &"dev":
				return "Dev: you own a horse now. It comes by itself after a few calm seconds."
	return ""


## The big banner for an event: [title, line, colour], [] = none.
static func banner(kind: StringName, d: Dictionary) -> Array:
	if kind == &"horse_changed" and d.what == &"bought":
		return ["Your first horse", "Tap Mount, or stay out of fights for %s seconds" % str(TownData.horse().autoMount), UiTheme.RARITY[&"orb"]]
	return []
