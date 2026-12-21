class_name BagWindow
extends Control
## Your gear and bags: the bag button above the action bar, and the window it opens. What you wear is on the left with
## your totals under it, the 16 bag squares on the right (the edge is the rarity). Tapping one lays its card over the
## window: what it is, how it compares, and Wear or Take off. Reads PlayerModel only, and only when an event says
## something changed; nothing here runs per frame. The card sits above the squares, so they never move under your thumb
## and the window stays low: you, the health bars and the action bar stay in sight while you only look around in it.

signal opened
signal closed
signal wear_pressed(square: int)
signal unwear_pressed(slot: StringName)

const SQUARES := 16
const COLS := 4
const WORN_COLS := 3
const CELL := 86.0
const GAP := 6.0
const SPLIT := 20.0                       # between what you wear and the bags
const HEAD_H := 90.0
const CARD_BUTTON := Vector2(170, 88)
const FLOOR := 146.0                      # page px kept free at the bottom: action bar, its numbers and the XP bar
const TAP_MS := 300                       # a quick touch outside closes; a held or dragged one is steering
const TAP_SLOP := 16.0
const STAT_WORDS := {&"armor_class": "armor", &"stamina": "stamina", &"strength": "strength", &"dexterity": "dexterity",
	&"wisdom": "wisdom", &"intelligence": "intelligence"}

var state: GameState
var me := -1
var _panel: Control
var _grid: Grid
var _button: BagButton
var _title: Label
var _copper: Label
var _waiting: Label
var _total_names: Array[Label] = []       # two columns of three
var _total_values: Array[Label] = []
var _card: Control
var _name: Label
var _kind: Label
var _stats: Label
var _change: Label
var _note: Label
var _problem: Label
var _act: UiTheme.TouchButton
var _picked := -1                         # square on the grid: the worn slots first, then the bags
var _picked_entry: Dictionary = {}
var _stale := false                       # a refresh is already on its way this frame
var _warming := false
var _touch := -1                          # a touch outside the window that may turn out to be a closing tap
var _touch_at := Vector2.ZERO
var _touch_t := 0


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_button = BagButton.new()
	_button.size = Vector2(92, 92)
	_button.pressed.connect(toggle)
	add_child(_button)
	_panel = _plate()
	_card = _plate()
	_build()
	s.events.listen(_on_event)
	_refresh()


func _plate() -> Control:
	var c := Control.new()
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.visible = false
	c.draw.connect(func() -> void: UiTheme.draw_panel(c))
	add_child(c)
	return c


func _build() -> void:
	var pad := UiTheme.PAD
	var worn_w := CELL * WORN_COLS + GAP * (WORN_COLS - 1)
	var bags_w := CELL * COLS + GAP * (COLS - 1)
	_grid = Grid.new()
	for i in Gear.SLOTS.size():
		_grid.rects.append(Rect2(Vector2(i % WORN_COLS, i / WORN_COLS) * (CELL + GAP), Vector2(CELL, CELL)))
		_grid.names.append("Off-hand" if Gear.SLOTS[i] == &"offhand" else String(Gear.SLOTS[i]).capitalize())
	for i in SQUARES:
		_grid.rects.append(Rect2(Vector2(worn_w + SPLIT, 0) + Vector2(i % COLS, i / COLS) * (CELL + GAP), Vector2(CELL, CELL)))
	_grid.position = Vector2(pad, HEAD_H + 4)
	_grid.size = Vector2(worn_w + SPLIT + bags_w, bags_w)
	_grid.tapped.connect(_pick)
	_panel.add_child(_grid)
	_panel.size = Vector2(_grid.size.x + pad * 2, _grid.position.y + _grid.size.y + pad)
	var bags_x := pad + worn_w + SPLIT
	_copper = UiTheme.label(_panel, UiTheme.BODY, UiTheme.COPPER)
	_copper.position = Vector2(pad + 4, 30)
	_title = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_waiting = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.WARN)
	_waiting.position = Vector2(bags_x, 50)
	var shut := UiTheme.TouchButton.new()
	shut.text = "Close"
	shut.size = Vector2(130, 80)
	shut.position = Vector2(_panel.size.x - 130 - 8, 8)
	shut.pressed.connect(close)
	_panel.add_child(shut)
	# Your totals fill the space under the nine worn squares.
	var top := _grid.position.y + (CELL + GAP) * WORN_COLS + 1
	var col := (worn_w - 14.0) / 2.0
	for c in 2:
		for value: bool in [false, true]:
			var l := UiTheme.label(_panel, UiTheme.SMALL, UiTheme.INK if value else UiTheme.DIM)
			l.position = Vector2(pad + c * (col + 14.0), top)
			l.size = Vector2(col, 84)
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT if value else HORIZONTAL_ALIGNMENT_LEFT
			(_total_values if value else _total_names).append(l)
	_total_names[0].text = "Health\nArmor\nStamina"
	_total_names[1].text = "Strength\nDexterity\nCrit"
	_name = UiTheme.label(_card, UiTheme.HEAD, UiTheme.INK, true)
	_kind = UiTheme.label(_card, UiTheme.SMALL, UiTheme.DIM, true)
	_stats = UiTheme.label(_card, UiTheme.BODY, UiTheme.INK, true)
	_change = UiTheme.label(_card, UiTheme.BODY, UiTheme.INK, true)
	_note = UiTheme.label(_card, UiTheme.SMALL, UiTheme.DIM, true)
	_problem = UiTheme.label(_card, UiTheme.SMALL, UiTheme.WARN, true)
	_act = UiTheme.TouchButton.new()
	_act.main = true
	_act.font_size = UiTheme.HEAD
	_act.size = CARD_BUTTON
	_act.pressed.connect(_on_act)
	_card.add_child(_act)
	_card.size.x = _panel.size.x


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - _panel.size.x) / 2.0), page_size.y - FLOOR - _panel.size.y)
	_button.position = Vector2(page_size.x - _button.size.x - 11, page_size.y - FLOOR - _button.size.y)
	_place_card()
	# The pictures pick their whole-number size from the page's scale.
	_grid.queue_redraw()


func open() -> void:
	if _warming:
		_end_warm()
	if is_open():
		return
	_picked = -1
	_button.fresh = false
	_panel.visible = true
	_button.visible = false                # the window lies over it
	_refresh()
	opened.emit()


func close() -> void:
	if not is_open():
		return
	_panel.visible = false
	_card.visible = false
	_button.visible = true
	_touch = -1
	closed.emit()


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


## True where a press belongs to the window or its button (page px), so the world shouldn't hear it.
func covers(page_pos: Vector2) -> bool:
	if not is_open():
		return Rect2(_button.position, _button.size).has_point(page_pos)
	return Rect2(_panel.position, _panel.size).has_point(page_pos) or (_card.visible and Rect2(_card.position, _card.size).has_point(page_pos))


## Draws the full window and a card once, nearly invisible, so opening it the first time doesn't stop the game (see
## DeathPanel.warm). Call after layout(), behind the loading veil. The bag button works meanwhile.
func warm() -> void:
	if is_open() or _warming:
		return
	UiTheme.warm_items()
	_warming = true
	UiTheme.ghost(_panel, true)
	UiTheme.ghost(_card, true)
	_grid.items.clear()
	for i in _grid.rects.size():
		_grid.items.append({"id": &"gravemail", "n": 1234567890 if i == 10 else 1, "lv": i} if i % 2 == 0 else {})
		_grid.marks.append(["up", "down"][i / 2 % 2])
	_title.text = UiTheme.LETTERS
	_copper.text = UiTheme.LETTERS
	_waiting.text = UiTheme.LETTERS
	for l: Label in [_name, _kind, _stats, _change, _note, _problem]:
		l.text = UiTheme.LETTERS
	_act.text = "Take off Wear"
	_fit_card()
	_grid.queue_redraw()
	_panel.visible = true
	_card.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:                             # opened for real in the meantime
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	_card.visible = false
	UiTheme.ghost(_panel, false)
	UiTheme.ghost(_card, false)


## Only touches nothing else took get here. A quick tap on the world closes the window; steering leaves it open, so you
## can walk out of trouble while you look.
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
		&"loot":
			_button.fresh = _button.fresh or not is_open()
			_refresh_soon()
		&"bags_changed", &"mob_killed", &"level_up":    # a kill pays copper, a level gives health
			_refresh_soon()
		&"worn_changed":
			# The card follows the piece you just put on; taking one off leaves nothing to look at.
			if is_open():
				_picked = Gear.SLOTS.find(d.slot) if d.id != &"" else -1
				_picked_entry = state.player(me).worn.get(d.slot, {})
			_refresh_soon()
		&"cast_failed":
			if d.get("why", &"") == &"bags_full" and is_open() and _picked >= 0:
				_problem.text = "Your bags are full, so it has nowhere to go."
				_fit_card()
		&"died":
			close()                        # the death panel needs the room


## Several drops can land in one tick; the squares are redrawn once, after all of them.
func _refresh_soon() -> void:
	if not _stale:
		_stale = true
		_refresh.call_deferred()


func _refresh() -> void:
	_stale = false
	var p := state.player(me)
	if p == null:
		return
	_button.full = not p.over.is_empty()
	if not is_open():
		return
	_grid.items.clear()
	_grid.marks.clear()
	for slot in Gear.SLOTS:
		_grid.items.append(p.worn.get(slot, {}))
		_grid.marks.append("")
	var used := 0
	for b in p.bags:
		_grid.items.append(b)
		_grid.marks.append(Gear.compare(p, b))
		used += 0 if b.is_empty() else 1
	_title.text = "Bags  %d/%d" % [used, SQUARES]
	_title.position = Vector2(_waiting.position.x, 28.0 if p.over.is_empty() else 12.0)
	_waiting.text = "" if p.over.is_empty() else "%d waiting" % p.over.size()
	_copper.text = "%d copper" % p.copper
	_total_values[0].text = "%d\n%s\n%s" % [int(p.max_hp()), _num(p.cls.armor_class + p.stat(&"armor_class")), _num(p.stat(&"stamina"))]
	_total_values[1].text = "%s\n%s\n%s%%" % [_num(p.stat(&"strength")), _num(p.stat(&"dexterity")), _num(Rules.crit_chance(p) * 100.0)]
	if _picked >= 0 and not is_same(_grid.items[_picked], _picked_entry):
		_picked = -1                       # what you were looking at has gone
	_show_card()


func _pick(i: int) -> void:
	_picked = -1 if i == _picked or _grid.items[i].is_empty() else i
	_picked_entry = _grid.items[_picked] if _picked >= 0 else {}
	_show_card()


var _acted := 0                   # when the button was last pressed (ms)


func _on_act() -> void:
	# Wear turns into Take off in the same spot, so a quick double tap must not undo itself.
	if _picked < 0 or Time.get_ticks_msec() - _acted < 500:
		return
	_acted = Time.get_ticks_msec()
	if _picked < Gear.SLOTS.size():
		unwear_pressed.emit(Gear.SLOTS[_picked])
	else:
		wear_pressed.emit(_picked - Gear.SLOTS.size())


func _show_card() -> void:
	_grid.picked = _picked
	_grid.queue_redraw()
	_card.visible = _picked >= 0
	if _picked < 0:
		return
	var p := state.player(me)
	var b := _picked_entry
	var id := StringName(b.id)
	var it := UiTheme.item(id)
	var n: int = b.get("n", 1)
	var lv: int = b.get("lv", 0)
	var worn_now := _picked < Gear.SLOTS.size()
	var kind: Array[String] = []
	var note: Array[String] = []
	_name.text = UiTheme.item_name(id) + ("" if n == 1 else " ×%d" % n)
	_name.add_theme_color_override("font_color", UiTheme.rarity_color(it.rarity) if it else UiTheme.INK)
	_stats.text = _words(Gear.item_stats(b))
	_change.text = ""
	_problem.text = ""
	_act.visible = false
	if it:
		if it.slot != &"":
			kind.append(_grid.names[Gear.SLOTS.find(it.slot)])
		if it.rarity != &"key" and it.rarity != &"orb":       # those two say what they are in their description
			kind.append(String(it.rarity).capitalize())
		if it.slot != &"" and lv > 0:
			kind.append("Level %d" % mini(lv, Gear.CAP))
		if worn_now:
			kind.append("Worn")
		if it.description != "":
			note.append(it.description)
		var trick: Dictionary = it.tricks.get(String(p.cls.id), it.tricks.get("all", {}))
		if trick.has("desc"):
			note.append(trick.desc)          # a pink's own trick for your class
		if it.value > 0:
			note.append("Worth %d copper." % (it.value * n))
		if worn_now:
			_act.visible = true
			_act.text = "Take off"
		elif it.slot != &"":
			_act.visible = Gear.can_wear(p, id)
			_act.text = "Wear"
			if _act.visible:
				_compare(p, b, it.slot)
			else:
				_problem.text = "Your class can't use this."
	_kind.text = " · ".join(kind)
	_note.text = "\n".join(note)
	_fit_card()


## What you'd gain and lose by wearing this instead, in words; the first word says the same as the arrow.
func _compare(p: PlayerModel, b: Dictionary, slot: StringName) -> void:
	var old: Dictionary = p.worn.get(slot, {})
	if old.is_empty():
		_change.text = "You wear nothing there now."
		_change.add_theme_color_override("font_color", UiTheme.BETTER)
		return
	var diff := Gear.item_stats(b)
	var had := Gear.item_stats(old)
	for k: StringName in had:
		diff[k] = diff.get(k, 0.0) - had[k]
	var mark := Gear.compare(p, b)
	var than: String = {"up": "Better than your", "down": "Worse than your"}.get(mark, "About the same as your")
	var words := _words(diff)
	_change.text = "%s %s%s" % [than, UiTheme.item_name(old.id), ":\n" + words if words != "" else "."]
	_change.add_theme_color_override("font_color", {"up": UiTheme.BETTER, "down": UiTheme.WARN}.get(mark, UiTheme.INK))


## The card is as tall as its words need, and stands on the window's top edge.
func _fit_card() -> void:
	var pad := UiTheme.PAD
	var y := UiTheme.stack([_name, _kind, _stats, _change, _note, _problem], Vector2(pad + 4, 12), _card.size.x - CARD_BUTTON.x - pad * 3, 5)
	_card.size.y = maxf(y + 9, CARD_BUTTON.y + pad * 2)
	_act.position = _card.size - CARD_BUTTON - Vector2(pad, pad)
	_card.queue_redraw()
	_place_card()


func _place_card() -> void:
	_card.position = _panel.position - Vector2(0, _card.size.y + 6)


## One decimal at most, none when it's whole (state.js r1).
static func _num(v: float) -> String:
	return String.num(snappedf(v, 0.1), 1).trim_suffix(".0")


## "+3 armor, -1 strength"; what rounds to nothing is left out.
static func _words(st: Dictionary) -> String:
	var out: Array[String] = []
	for k: StringName in STAT_WORDS:
		var v := snappedf(st.get(k, 0.0), 0.1)
		if v != 0.0:                       # \u00a0: a line never breaks between the number and its word
			out.append("%s%s\u00a0%s" % ["+" if v > 0.0 else "", _num(v), STAT_WORDS[k]])
	return ", ".join(out)


## All 25 squares, drawn as one control: all boxes, then all pictures, then all numbers, so Godot can send each lot to
## the screen in one go instead of 25 separate squares.
class Grid:
	extends Control

	signal tapped(i: int)

	var rects: Array[Rect2] = []
	var names: Array[String] = []          # the worn slots' names, shown while empty
	var items: Array[Dictionary] = []
	var marks: Array[String] = []          # "up" or "down" against what's worn
	var picked := -1

	func _gui_input(e: InputEvent) -> void:
		if not e is InputEventScreenTouch:
			return
		accept_event()
		if e.pressed:
			for i in items.size():
				if rects[i].grow(GAP / 2.0).has_point(e.position):
					tapped.emit(i)
					return

	func _draw() -> void:
		var font := get_theme_default_font()
		for i in items.size():
			var r := rects[i]
			var full := not items[i].is_empty()
			var edge := UiTheme.IRON_DIM
			if full:
				var it := UiTheme.item(items[i].id)
				edge = UiTheme.rarity_color(it.rarity if it else &"common")
			draw_rect(r, edge)
			draw_rect(r.grow(-3 if full else -2), UiTheme.WELL_FULL if full else UiTheme.WELL)
			if i == picked:
				draw_rect(r.grow(-4), UiTheme.PICKED)
				draw_rect(r.grow(-6), UiTheme.WELL_PICKED)
		var bare: Array[int] = []          # squares whose item has no picture
		for i in items.size():
			if not items[i].is_empty() and not UiTheme.draw_icon(self, items[i].id, rects[i].get_center(), 66.0):
				bare.append(i)
		for i in items.size():
			if not items[i].is_empty():
				_draw_mark(marks[i], Vector2(rects[i].end.x - 18, rects[i].position.y + 18))
		for i in items.size():
			var r := rects[i]
			if items[i].is_empty():
				if i < names.size():
					draw_string(font, r.position + Vector2(0, CELL / 2.0 + 6), names[i], HORIZONTAL_ALIGNMENT_CENTER, CELL, 18, UiTheme.IRON.lightened(0.2))
				continue
			var n: int = items[i].get("n", 1)
			var lv: int = items[i].get("lv", 0)
			if lv > 0:
				UiTheme.draw_text(self, str(mini(lv, Gear.CAP)), r.position + Vector2(9, 25), UiTheme.SMALL, UiTheme.DIM)
			if n > 1:
				var w := UiTheme.text_width(self, str(n), UiTheme.BODY)
				UiTheme.draw_text(self, str(n), r.end - Vector2(w + 9, 10), UiTheme.BODY, UiTheme.INK)
		for i in bare:
			draw_multiline_string(font, rects[i].position + Vector2(5, 34), UiTheme.item_name(items[i].id),
				HORIZONTAL_ALIGNMENT_CENTER, CELL - 10, 18, 3, UiTheme.INK)

	## Better points up, worse points down, so it reads without the colour.
	func _draw_mark(mark: String, c: Vector2) -> void:
		if mark != "up" and mark != "down":
			return
		var d := -1.0 if mark == "up" else 1.0
		for part: Array in [[12.0, Color.BLACK], [8.0, UiTheme.BETTER if mark == "up" else UiTheme.WARN]]:
			var s: float = part[0]
			draw_colored_polygon(PackedVector2Array([c + Vector2(-s, -d * s * 0.7), c + Vector2(s, -d * s * 0.7), c + Vector2(0, d * s)]), part[1])


## The button that opens the bags: the web game's little pouch (css #pbag), with a dot when something new is inside.
class BagButton:
	extends UiTheme.TouchButton

	var fresh := false:
		set(v):
			fresh = v
			queue_redraw()
	var full := false:
		set(v):
			if v != full:
				full = v
				queue_redraw()

	func _draw() -> void:
		super()
		var pouch := StyleBoxFlat.new()
		pouch.bg_color = Color("#b08a52")
		pouch.border_color = Color("#0b0a0f")
		pouch.set_border_width_all(3)
		pouch.corner_radius_top_left = 9
		pouch.corner_radius_top_right = 9
		pouch.corner_radius_bottom_left = 15
		pouch.corner_radius_bottom_right = 15
		var r := Rect2(size.x / 2.0 - 19, 13, 38, 38)
		draw_style_box(pouch, r)
		draw_rect(Rect2(r.position + Vector2(5, 5), Vector2(28, 7)), Color("#6e5230"))
		var word := "Full" if full else "Bags"
		var w := UiTheme.text_width(self, word, UiTheme.SMALL)
		draw_string(get_theme_default_font(), Vector2((size.x - w) / 2.0, size.y - 14), word, HORIZONTAL_ALIGNMENT_LEFT, -1,
			UiTheme.SMALL, UiTheme.WARN if full else UiTheme.INK)
		if fresh:
			draw_circle(Vector2(size.x - 14, 14), 11, Color.BLACK)
			draw_circle(Vector2(size.x - 14, 14), 8, UiTheme.FRESH)
