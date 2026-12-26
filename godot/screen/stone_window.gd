class_name StoneWindow
extends Control
## The Seeing Stone's window (js/ui.js renderOrb, js/quest.js questCard): the quest with both parts and their Turn in
## buttons, orbs and dust, and what the stone breaks as you pick it up. Opened by the rules (`open_window`, "stone") or by
## open(). Reads PlayerModel, only when an event says something changed. It sits low like the bags, so there is room above
## it for the wizard's words.

signal opened
signal closed
signal picked(name: StringName)           # nothing to pick here; every town window has it
signal turn_in_pressed(part: StringName)
signal make_orb_pressed
signal auto_pressed(level: int)
signal said(text: String)                 # a line for the log

const NAME := &"stone"
const PANEL_W := 698.0
const SIDE := 20.0
const HEAD_H := 92.0
const BUTTON_H := 80.0
const FLOOR := 146.0                      # page px kept free at the bottom, as the bags do
const STONE_PX := 4.0
const TAP_MS := 300                       # a quick touch outside closes; a held or dragged one is steering
const TAP_SLOP := 16.0
const AUTO := [["Off", "Keep everything you pick up."], ["White", "White gear breaks into dust."],
	["Up to green", "White and green gear break into dust."], ["Up to blue", "White, green and blue gear break into dust."]]
const AUTO_NEVER := " Only gear as you pick it up. Never what you wear, starred items, pinks or enchanted items."
const ALL_DONE := "Brother Iris is gone. The wizard will call you when he needs you again."
const BOTH := "Both parts count at the same time; turn each in here as soon as it's done. The map marks where to go."
const GEM_TIP := "First time? Take your Enchant Orb to the gem cutter in Town 1 and tap them. They will walk you through your first enchant."
const DUST_TIP := "Break down gear you don't need (tap it in your bags) to get dust. Enchanting itself happens at the gem cutter."

var state: GameState
var me := -1
var _panel: Control
var _face: Control                        # the stone in the title bar
var _quest: Label
var _intro: Label
var _rows: Array[Row] = []
var _hint: Label
var _tip: Label
var _purse_head: Label
var _purse: Label
var _make: UiTheme.TouchButton
var _dust_tip: Label
var _auto_head: Label
var _auto: Array[UiTheme.TouchButton] = []
var _auto_line: Label
var _lines: Array[float] = []             # thin lines across, page px from the panel's top
var _stale := false
var _warming := false
var _seen_eye := -1
var _touch := -1
var _touch_at := Vector2.ZERO
var _touch_t := 0


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.size.x = PANEL_W
	_panel.draw.connect(_draw_panel)
	add_child(_panel)
	_face = Control.new()
	_face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_face.position = Vector2(12, 16)
	_face.draw.connect(_draw_face)
	_panel.add_child(_face)
	var title := UiTheme.label(_panel, UiTheme.TITLE, UiTheme.INK)
	title.text = "Seeing Stone"
	title.position = Vector2(84, 24)
	var shut := _button("Close", UiTheme.BODY, close)
	shut.size = Vector2(130, 80)
	shut.position = Vector2(PANEL_W - 130 - 8, 6)
	_quest = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK, true)
	_intro = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
	for part in Quests.PARTS:
		var r := Row.new()
		r.part = part
		r.words = UiTheme.label(_panel, UiTheme.BODY, UiTheme.INK, true)
		r.pay = UiTheme.label(_panel, UiTheme.BODY, UiTheme.COPPER)
		r.pay.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		r.button = _button("", UiTheme.BODY, func() -> void: turn_in_pressed.emit(part))
		r.button.main = true
		_rows.append(r)
	_hint = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM, true)
	_tip = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.FRESH, true)
	_purse_head = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	_purse_head.text = "Orbs and dust"
	_purse = UiTheme.label(_panel, UiTheme.BODY, UiTheme.rarity_color(&"orb"))
	_make = _button("", UiTheme.BODY, func() -> void: make_orb_pressed.emit())
	_dust_tip = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM, true)
	_dust_tip.text = DUST_TIP
	_auto_head = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM)
	_auto_head.text = "Auto-disenchant"
	for i in AUTO.size():
		_auto.append(_button(AUTO[i][0], UiTheme.SMALL, func() -> void:
			auto_pressed.emit(i)
			said.emit("Auto-disenchant: %s." % String(AUTO[i][0]).to_lower())))
	_auto_line = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.DIM, true)
	s.events.listen(_on_event)


func _button(text: String, font_size: int, then: Callable) -> UiTheme.TouchButton:
	var b := UiTheme.TouchButton.new()
	b.text = text
	b.font_size = font_size
	b.pressed.connect(then)
	_panel.add_child(b)
	return b


func layout(page_size: Vector2) -> void:
	size = page_size
	_place()


func open() -> void:
	if _warming:
		_end_warm()
	if is_open():
		return
	_panel.visible = true
	_refresh()
	get_tree().process_frame.connect(_place, CONNECT_ONE_SHOT)   # wrapped words only know their height a frame after they get a width
	opened.emit()


func close() -> void:
	if not is_open():
		return
	_panel.visible = false
	_touch = -1
	closed.emit()


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


func covers(page_pos: Vector2) -> bool:
	return is_open() and rect().has_point(page_pos)


## Where it stands (page px): the talk panel goes right above it.
func rect() -> Rect2:
	return Rect2(_panel.position, _panel.size)


## Draws it once, nearly invisible, so the first real opening costs nothing (see DeathPanel.warm).
func warm() -> void:
	if is_open() or _warming:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_refresh()
	for l: Label in [_quest, _intro, _hint]:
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


## A quick tap on the world closes it; steering leaves it open (as the bags do).
func _unhandled_input(e: InputEvent) -> void:
	if not is_open() or not e is InputEventScreenTouch:
		return
	var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
	if e.pressed:
		if _touch == -1 and not covers(at):
			_touch = e.index
			_touch_at = at
			_touch_t = Time.get_ticks_msec()
	elif e.index == _touch:
		_touch = -1
		if Time.get_ticks_msec() - _touch_t < TAP_MS and at.distance_to(_touch_at) < TAP_SLOP:
			close()


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	match kind:
		&"open_window":
			if d.window == NAME:
				open()
		&"quest_changed", &"town_changed", &"bags_changed", &"level_up":
			if is_open() and not _stale:
				_stale = true
				_refresh.call_deferred()
		&"died":
			close()


func _process(_d: float) -> void:
	if is_open() and SeeingStone.eye() != _seen_eye:
		_seen_eye = SeeingStone.eye()
		_face.queue_redraw()


func _draw_face() -> void:
	var s := maxf(0.01, _face.get_global_transform_with_canvas().get_scale().x)
	SeeingStone.draw(_face, SeeingStone.Frame.REST, SeeingStone.eye(), Rect2(Vector2.ZERO, Vector2.ONE * SeeingStone.CELL * maxf(1.0, roundf(STONE_PX * s)) / s))


func _draw_panel() -> void:
	UiTheme.draw_panel(_panel)
	for y in _lines:
		_panel.draw_line(Vector2(SIDE, y), Vector2(PANEL_W - SIDE, y), UiTheme.IRON_DIM, 2.0)


func _refresh() -> void:
	_stale = false
	var p := state.player(me)
	if p == null:
		return
	var q := Quests.current(p)
	_quest.text = "Quest" if q.is_empty() else "Quest: " + str(q.name)
	_intro.text = ALL_DONE if q.is_empty() else str(q.intro)
	for r in _rows:
		r.shown = Quests.has_part(q, r.part)
		if not r.shown:
			continue
		var d: Dictionary = q[String(r.part)]
		var handed := Quests.turned_in(p, r.part)
		var ready := Quests.done(p, r.part)
		var pay := Quests.xp(state, p, r.part)
		r.words.text = Quests.count_text(d, int(p.quest[Quests.COUNT[r.part]]))
		r.words.modulate = Color(1, 1, 1, 0.55 if handed else 1.0)
		r.pay.text = "turned in" if handed else "" if ready else "%d XP" % pay
		r.pay.modulate = r.words.modulate
		r.button.text = "Turn in · %d XP" % pay
		r.ready = ready and not handed
	_hint.text = "" if q.is_empty() else BOTH
	_tip.text = "" if p.stone.gem_tip else GEM_TIP
	var need := int(TownData.shop().dustPerOrb)
	_purse.text = "Orbs %d · Dust %d/%d" % [Bags.in_squares(p, &"orb1"), p.dust, need]
	_make.text = "Make orb · %d dust" % need
	var can := p.dust >= need
	_make.modulate.a = 1.0 if can else 0.45
	_make.mouse_filter = Control.MOUSE_FILTER_STOP if can else Control.MOUSE_FILTER_IGNORE
	for i in _auto.size():
		_auto[i].main = i == p.auto_dust
		_auto[i].queue_redraw()
	_auto_line.text = AUTO[p.auto_dust][1] + (AUTO_NEVER if p.auto_dust > 0 else "")
	_place()


## Everything under each other; the panel is as tall as it needs, its foot always on the same spot.
func _place() -> void:
	if _panel == null:
		return
	var w := PANEL_W - SIDE * 2.0
	_lines = [HEAD_H - 4.0]
	var y := UiTheme.stack([_quest, _intro], Vector2(SIDE, HEAD_H + 4.0), w, 4.0)
	for r in _rows:
		r.words.visible = r.shown
		r.pay.visible = r.shown and not r.ready
		r.button.visible = r.shown and r.ready
		if not r.shown:
			continue
		var h := BUTTON_H + 8.0 if r.ready else 46.0
		var side_w := UiTheme.text_width(self, r.button.text, UiTheme.BODY) + 44.0 if r.ready else 140.0
		r.words.position = Vector2(SIDE, y)
		r.words.size = Vector2(w - side_w - 12.0, h)
		r.words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.pay.position = Vector2(PANEL_W - SIDE - side_w, y)
		r.pay.size = Vector2(side_w, h)
		r.pay.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.button.position = Vector2(PANEL_W - SIDE - side_w, y + 4.0)
		r.button.size = Vector2(side_w, BUTTON_H)
		r.button.queue_redraw()
		y += h
		_lines.append(y)
	y = UiTheme.stack([_hint, _tip], Vector2(SIDE, y + 6.0), w, 8.0) + 6.0
	_lines.append(y - 2.0)
	var mw := 270.0
	_purse_head.position = Vector2(SIDE, y + 10.0)
	_purse.position = Vector2(SIDE, y + 38.0)
	_make.position = Vector2(PANEL_W - SIDE - mw, y + 6.0)
	_make.size = Vector2(mw, BUTTON_H)
	y = UiTheme.stack([_dust_tip], Vector2(SIDE, y + BUTTON_H + 12.0), w, 6.0)
	_lines.append(y)
	_auto_head.position = Vector2(SIDE, y + 6.0)
	y += 38.0
	var bw := (w - 8.0 * (AUTO.size() - 1)) / AUTO.size()
	for i in _auto.size():
		_auto[i].position = Vector2(SIDE + i * (bw + 8.0), y)
		_auto[i].size = Vector2(bw, BUTTON_H)
	y = UiTheme.stack([_auto_line], Vector2(SIDE, y + BUTTON_H + 8.0), w, 0.0)
	_panel.size = Vector2(PANEL_W, y + 12.0)
	_panel.position = Vector2(roundf((size.x - PANEL_W) / 2.0), size.y - FLOOR - _panel.size.y)
	_panel.queue_redraw()


## One part of the quest: its words, and what it pays or the button that hands it in.
class Row:
	extends RefCounted
	var part: StringName
	var words: Label
	var pay: Label
	var button: UiTheme.TouchButton
	var shown := false
	var ready := false
