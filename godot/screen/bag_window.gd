class_name BagWindow
extends Control
## Your bags: the bag button above the action bar, and the window it opens. 16 squares on the left (the edge is the
## rarity), the tapped item's card on the right. Reads PlayerModel only, and only when an event says something changed;
## nothing here runs per frame. The game goes on behind it: the window sits under the middle of the screen, so you,
## the health bars and the action bar all stay in sight.

signal opened
signal closed

const SQUARES := 16
const COLS := 4
const CELL := 94.0
const GAP := 6.0
const HEAD_H := 64.0
const CARD_W := 250.0
const FLOOR := 146.0                      # page px kept free at the bottom: action bar, its numbers and the XP bar
const TAP_MS := 300                       # a quick touch outside closes; a held or dragged one is steering
const TAP_SLOP := 16.0
## js/data/items.js ILV: a level 1 drop has 40% of the item's stats, rising evenly to all of them at level 14.
const LEVEL_LOW := 0.4
const LEVEL_CAP := 14
const STATS := [[&"armor_class", "armor"], [&"stamina", "stamina"], [&"strength", "strength"], [&"dexterity", "dexterity"],
	[&"wisdom", "wisdom"], [&"intelligence", "intelligence"]]
const SLOT_NAMES := {&"offhand": "Off-hand"}

var state: GameState
var me := -1
var _panel: Control
var _grid: Grid
var _button: BagButton
var _close: UiTheme.TouchButton
var _title: Label
var _copper: Label
var _card: ScrollContainer
var _name: Label
var _kind: Label
var _stats: Label
var _note: Label
var _waiting: Label
var _picked := -1
var _picked_id := &""
var _stale := false                       # a refresh is already on its way this frame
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
	_panel = Control.new()
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.visible = false
	_panel.draw.connect(func() -> void: UiTheme.draw_panel(_panel))
	add_child(_panel)
	_build()
	s.events.listen(_on_event)
	_refresh()


func _build() -> void:
	var side := CELL * COLS + GAP * (COLS - 1)
	var pad := UiTheme.PAD
	_panel.size = Vector2(pad * 3 + side + CARD_W, HEAD_H + side + pad * 2)
	_title = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_title.position = Vector2(pad + 4, 16)
	_copper = UiTheme.label(_panel, UiTheme.BODY, UiTheme.COPPER)
	_copper.position = Vector2(pad + 160, 19)
	_copper.size = Vector2(side - 160, 32)
	_copper.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_close = UiTheme.TouchButton.new()
	_close.text = "Close"
	_close.size = Vector2(120, 56)
	_close.position = Vector2(_panel.size.x - 120 - 10, 10)
	_close.pressed.connect(close)
	_panel.add_child(_close)
	_grid = Grid.new()
	_grid.position = Vector2(pad, HEAD_H + pad)
	_grid.size = Vector2(side, side)
	_grid.tapped.connect(_pick)
	_panel.add_child(_grid)
	# The card scrolls if an item ever has more to say than fits.
	_card = ScrollContainer.new()
	_card.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_card.position = Vector2(pad * 2 + side, HEAD_H + pad)
	_card.size = Vector2(CARD_W, side)
	_panel.add_child(_card)
	var lines := VBoxContainer.new()
	lines.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lines.add_theme_constant_override("separation", 8)
	lines.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_child(lines)
	_name = UiTheme.label(lines, UiTheme.HEAD, UiTheme.INK, true)
	_kind = UiTheme.label(lines, UiTheme.SMALL, UiTheme.DIM, true)
	_stats = UiTheme.label(lines, UiTheme.BODY, UiTheme.INK, true)
	_note = UiTheme.label(lines, UiTheme.SMALL, UiTheme.DIM, true)
	_waiting = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.WARN, true)
	_waiting.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_waiting.position = Vector2(_card.position.x, _card.position.y + side - 56)
	_waiting.size = Vector2(CARD_W, 56)


func layout(page_size: Vector2) -> void:
	size = page_size
	_panel.position = Vector2(roundf((page_size.x - _panel.size.x) / 2.0), page_size.y - FLOOR - _panel.size.y)
	_button.position = Vector2(page_size.x - _button.size.x - 11, page_size.y - FLOOR - _button.size.y)
	# The pictures pick their whole-number size from the page's scale.
	_grid.queue_redraw()


func open() -> void:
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
	_button.visible = true
	_touch = -1
	closed.emit()


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


func is_open() -> bool:
	return _panel != null and _panel.visible


## True where a press belongs to the window or its button (page px), so the world shouldn't hear it.
func covers(page_pos: Vector2) -> bool:
	var c: Control = _panel if is_open() else _button
	return Rect2(c.position, c.size).has_point(page_pos)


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
		&"bags_changed", &"mob_killed":    # a kill pays copper
			_refresh_soon()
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
	var over: Variant = p.get(&"over")
	var waits: int = over.size() if over is Array else 0
	_button.full = waits > 0
	if not is_open():
		return
	_grid.items.clear()
	var used := 0
	for i in SQUARES:
		var b: Dictionary = p.bags[i] if i < p.bags.size() else {}
		_grid.items.append(b)
		used += 0 if b.is_empty() else 1
	_title.text = "Bags  %d/%d" % [used, SQUARES]
	_copper.text = "%d copper" % p.copper
	_waiting.text = "Bags full: %d waiting for a free square" % waits if waits > 0 else ""
	_card.size.y = _grid.size.y - (64.0 if waits > 0 else 0.0)
	if _picked >= 0 and StringName(_grid.items[_picked].get("id", &"")) != _picked_id:
		_picked = -1                       # what you were looking at has gone
	_show_card()


func _pick(i: int) -> void:
	_picked = -1 if i == _picked or _grid.items[i].is_empty() else i
	_picked_id = StringName(_grid.items[_picked].id) if _picked >= 0 else &""
	_card.scroll_vertical = 0
	_show_card()


func _show_card() -> void:
	_grid.picked = _picked
	_grid.queue_redraw()
	if _picked < 0:
		var empty := _grid.items.all(func(b: Dictionary) -> bool: return b.is_empty())
		_set_card("", UiTheme.INK, "", "", "Nothing here yet. Monsters drop things when you kill them." if empty else "Tap an item to see what it is.")
		return
	var b: Dictionary = _grid.items[_picked]
	var it := UiTheme.item(_picked_id)
	if it == null:
		_set_card(UiTheme.item_name(_picked_id), UiTheme.INK, "", "", "")
		return
	var n: int = b.get("n", 1)
	var lv: int = b.get("lv", 0)
	var kind: Array[String] = []
	var note: Array[String] = []
	if it.slot != &"":
		kind.append(SLOT_NAMES.get(it.slot, String(it.slot).capitalize()))
		note.append("You can't wear gear in this build yet.")
	if it.rarity != &"key" and it.rarity != &"orb":       # those two say what they are in their description
		kind.append(String(it.rarity).capitalize())
	if it.slot != &"" and lv > 0:
		kind.append("Level %d" % mini(lv, LEVEL_CAP))
	if it.description != "":
		note.push_front(it.description)
	var cls := state.player(me).cls.id
	var trick: Dictionary = it.tricks.get(String(cls), it.tricks.get("all", {}))
	if trick.has("desc"):
		note.push_front(trick.desc)          # a pink's own trick for your class
	if it.value > 0:
		note.append("Worth %d copper%s." % [it.value * n, "" if n == 1 else " for all %d" % n])
	_set_card(it.display_name + ("" if n == 1 else " ×%d" % n), UiTheme.rarity_color(it.rarity), " · ".join(kind),
		stat_lines(it, lv), "\n".join(note))


func _set_card(title: String, color: Color, kind: String, stats: String, note: String) -> void:
	var texts := {_name: title, _kind: kind, _stats: stats, _note: note}
	for l: Label in texts:
		l.text = texts[l]
		l.visible = l.text != ""
	_name.add_theme_color_override("font_color", color)


## One stat a line, at the strength this drop's level gives it (state.js itemStats: one decimal at most).
static func stat_lines(it: ItemDef, lv: int) -> String:
	var mul := 1.0 if lv <= 0 else LEVEL_LOW + (1.0 - LEVEL_LOW) * (clampi(lv, 1, LEVEL_CAP) - 1) / (LEVEL_CAP - 1)
	var out: Array[String] = []
	for s: Array in STATS:
		var v: int = it.get(s[0])
		if v != 0:
			out.append("+%s %s" % [String.num(snappedf(v * mul, 0.1), 1).trim_suffix(".0"), s[1]])
	return "\n".join(out)


## The 16 squares, drawn as one control: all boxes, then all pictures, then all numbers, so Godot can send each lot to
## the screen in one go instead of 16 separate squares.
class Grid:
	extends Control

	signal tapped(i: int)

	var items: Array[Dictionary] = []
	var picked := -1

	func _gui_input(e: InputEvent) -> void:
		if not e is InputEventScreenTouch:
			return
		accept_event()
		if e.pressed:
			for i in items.size():
				if _rect(i).grow(GAP / 2.0).has_point(e.position):
					tapped.emit(i)
					return

	func _rect(i: int) -> Rect2:
		return Rect2(Vector2(i % COLS, i / COLS) * (CELL + GAP), Vector2(CELL, CELL))

	func _draw() -> void:
		var bare: Array[int] = []          # squares whose item has no picture
		for i in items.size():
			var r := _rect(i)
			var it := UiTheme.item(items[i].id) if not items[i].is_empty() else null
			var full := not items[i].is_empty()
			var edge := UiTheme.IRON_DIM
			if full:
				edge = UiTheme.rarity_color(it.rarity if it else &"common")
			draw_rect(r, edge)
			draw_rect(r.grow(-3 if full else -2), UiTheme.WELL_FULL if full else UiTheme.WELL)
			if i == picked:
				draw_rect(r.grow(-4), UiTheme.PICKED)
				draw_rect(r.grow(-6), UiTheme.WELL_PICKED)
		for i in items.size():
			if not items[i].is_empty() and not UiTheme.draw_icon(self, items[i].id, _rect(i).get_center(), 66.0):
				bare.append(i)
		for i in items.size():
			if items[i].is_empty():
				continue
			var r := _rect(i)
			var n: int = items[i].get("n", 1)
			var lv: int = items[i].get("lv", 0)
			if lv > 0:
				UiTheme.draw_text(self, str(mini(lv, LEVEL_CAP)), r.position + Vector2(11, 28), UiTheme.SMALL, UiTheme.DIM)
			if n > 1:
				var w := UiTheme.text_width(self, str(n), UiTheme.BODY)
				UiTheme.draw_text(self, str(n), r.end - Vector2(w + 11, 12), UiTheme.BODY, UiTheme.INK)
		for i in bare:
			draw_multiline_string(get_theme_default_font(), _rect(i).position + Vector2(6, 34), UiTheme.item_name(items[i].id),
				HORIZONTAL_ALIGNMENT_CENTER, CELL - 12, 18, 3, UiTheme.INK)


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
