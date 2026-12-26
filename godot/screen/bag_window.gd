class_name BagWindow
extends Control
## Your gear and bags: the bag button above the action bar, and the window it opens. What you wear is on the left with
## your totals under it, the 16 bag squares on the right (the edge is the rarity). Tapping one lays its card over the
## window: what it is, how it compares, and Wear or Take off. Reads PlayerModel only, and only when an event says
## something changed; per frame it only checks whether you stepped up to or away from a townsperson. The card sits above the
## squares, so they never move under your thumb and the window stays low: you, the health bars and the action bar stay in sight
## while you only look around in it. With nothing picked, the same place holds what you can do here with all of it: sell junk,
## orbs, smelting, breaking down, the stone's auto dust, and the gem cutter's first-enchant hint.

signal opened
signal closed
signal wear_pressed(square: int)
signal unwear_pressed(slot: StringName)
signal service_pressed(what: StringName, square: int, slot: StringName)   # Intent.service
signal picked(name: StringName)           # the worn slot or the bag item's id that is picked now, "" = nothing

const NAME := &"bags"                     # PlayerModel.window while it's open

const SQUARES := 16
const COLS := 4
const WORN_COLS := 3
const CELL := 86.0
const GAP := 6.0
const SPLIT := 20.0                       # between what you wear and the bags
const HEAD_H := 90.0
const FLOOR := 146.0                      # page px kept free at the bottom: action bar, its numbers and the XP bar
const TWICE_MS := 500                     # buttons change under your thumb, so a quick double tap must not press the next one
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
var _act: ActButton                       # Wear / Take off
var _enchant: ActButton
var _move: ActButton
var _sell: ActButton
var _star: ActButton
var _break: ActButton                     # Break down, or Smelt at the smith
var _destroy: ActButton
var _card_buttons: Array[ActButton] = []
var _shut: UiTheme.TouchButton
var _purse: Label
var _shop: Control                        # what you can do here with all of it, where the card goes when something is picked
var _news: Label                          # what just happened, or why not (the log is behind the window)
var _tip: Label
var _hint: Label
var _got_it: ActButton
var _junk: ActButton
var _smelt: ActButton
var _make: ActButton
var _buy: ActButton
var _mode: ActButton
var _auto: ActButton
var _shop_buttons: Array[ActButton] = []
var _breaking := false                    # tap gear to break it down
var _near := -1                           # who is in reach, as last drawn
var _told: StringName                     # the last `picked`
var _picked := -1                         # square on the grid: the worn slots first, then the bags
var _picked_entry: Dictionary = {}
var _stale := false                       # a refresh is already on its way this frame
var _warming := false
var _outside := OutsideTap.new()


func setup(s: GameState, player_id: int) -> void:
	state = s
	me = player_id
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_button = BagButton.new()
	_button.size = Vector2(92, 92)
	_button.pressed.connect(toggle)
	add_child(_button)
	_panel = _plate()
	_shop = _plate()
	_card = _plate()
	_build()
	set_process(false)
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
	_purse = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.rarity_color(&"orb"))
	_purse.position = Vector2(pad + 4, 50)
	_title = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_waiting = UiTheme.label(_panel, UiTheme.SMALL, UiTheme.WARN)
	_waiting.position = Vector2(bags_x, 50)
	_shut = UiTheme.TouchButton.new()
	_shut.text = "Close"
	_shut.size = Vector2(130, 80)
	_shut.position = Vector2(_panel.size.x - 130 - 8, 8)
	_shut.pressed.connect(close)
	_panel.add_child(_shut)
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
	_enchant = _add_button(_card, _card_buttons, func() -> void: _ask(&"enchant"))
	_enchant.main = true
	_act = _add_button(_card, _card_buttons, _wear_or_off)
	_move = _add_button(_card, _card_buttons, func() -> void: _ask(&"move_enchant"))
	_sell = _add_button(_card, _card_buttons, func() -> void: _ask(&"sell"))
	_star = _add_button(_card, _card_buttons, func() -> void: _ask(&"unstar" if _is_starred() else &"star"))
	_break = _add_button(_card, _card_buttons, func() -> void: _ask(&"break_down"))
	_destroy = _add_button(_card, _card_buttons, func() -> void: _ask(&"destroy"))
	_break.warn = true
	_destroy.warn = true
	_destroy.text = "Destroy"
	_sell.text = "Sell"
	_card.size.x = _panel.size.x
	_news = UiTheme.label(_shop, UiTheme.BODY, UiTheme.FRESH, true)
	_tip = UiTheme.label(_shop, UiTheme.SMALL, UiTheme.INK, true)
	_hint = UiTheme.label(_shop, UiTheme.SMALL, UiTheme.DIM, true)
	_got_it = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"gem_tip"))
	_got_it.text = "Got it"
	_junk = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"sell_junk"))
	_smelt = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"smelt_all"))
	_make = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"make_orb"))
	_make.text = "Make orb"
	_make.sub = "%d dust" % TownData.shop().dustPerOrb
	_buy = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"buy_orb"))
	_buy.text = "Buy orb"
	_buy.sub = "%d copper" % TownData.shop().orbPrice
	_mode = _add_button(_shop, _shop_buttons, _switch_breaking)
	_auto = _add_button(_shop, _shop_buttons, func() -> void: _ask(&"auto_dust"))
	_auto.text = "Auto dust"
	_shop.size.x = _panel.size.x


func _add_button(on: Control, row: Array[ActButton], press: Callable) -> ActButton:
	var b := ActButton.new()
	on.add_child(b)
	row.append(b)
	b.pressed.connect(func() -> void:
		if Time.get_ticks_msec() - _acted >= TWICE_MS:
			_acted = Time.get_ticks_msec()
			press.call())
	return b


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
	_picked = -1
	_news.text = ""
	_breaking = false
	if is_open():                          # a townsperson opens it again: nothing picked, ready for them
		_refresh()
		return
	_button.fresh = false
	_panel.visible = true
	_button.visible = false                # the window lies over it
	_told = &""
	_refresh()
	set_process(true)
	opened.emit()


func close() -> void:
	if not is_open():
		return
	_panel.visible = false
	_card.visible = false
	_shop.visible = false
	_button.visible = true
	_outside.forget()
	set_process(false)
	closed.emit()


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


func is_open() -> bool:
	return _panel != null and _panel.visible and not _warming


## The dot on the button: something new is inside (the wizard points it out on his tour).
func mark_new() -> void:
	_button.fresh = not is_open()


## True where a press belongs to the window or its button (page px), so the world shouldn't hear it.
func covers(page_pos: Vector2) -> bool:
	if not is_open():
		return Rect2(_button.position, _button.size).has_point(page_pos)
	return [_panel, _card, _shop].any(func(c: Control) -> bool: return c.visible and Rect2(c.position, c.size).has_point(page_pos))


## The top edge of what is showing (page px), for whoever speaks above the window.
func top() -> float:
	return _card.position.y if _card.visible else _shop.position.y if _shop.visible else _panel.position.y


## Where to tap (page px), for the tour's glow; an empty Rect2 = not on screen right now.
##   portrait (the button that opens the bags), close, bag:<item id>, worn:<slot>, wear, enchant
func spot(what: StringName) -> Rect2:
	var parts := String(what).split(":")
	if what == &"portrait":
		return Rect2(_button.position, _button.size) if visible and _button.visible else Rect2()
	if not is_open():
		return Rect2()
	match parts[0]:
		"close":
			return Rect2(_panel.position + _shut.position, _shut.size)
		"wear":
			return _on_card(_act) if _act.text == "Equip" else Rect2()
		"enchant":
			return _on_card(_enchant)
		"worn":
			return _on_grid(Gear.SLOTS.find(StringName(parts[1])))
		"bag":
			for i in range(Gear.SLOTS.size(), _grid.items.size()):
				if _grid.items[i].get("id", &"") == StringName(parts[1]):
					return _on_grid(i)
	return Rect2()


func _on_card(b: ActButton) -> Rect2:
	return Rect2(_card.position + b.position, b.size) if _card.visible and b.visible else Rect2()


func _on_grid(i: int) -> Rect2:
	return Rect2(_panel.position + _grid.position + _grid.rects[i].position, _grid.rects[i].size) if i >= 0 else Rect2()


## Draws the full window and a card once, nearly invisible, so opening it the first time doesn't stop the game (see
## DeathPanel.warm). Call after layout(), behind the loading veil. The bag button works meanwhile.
func warm() -> void:
	if is_open() or _warming:
		return
	UiTheme.warm_items()
	_warming = true
	UiTheme.ghost(_panel, true)
	UiTheme.ghost(_card, true)
	UiTheme.ghost(_shop, true)
	_grid.items.clear()
	for i in _grid.rects.size():
		_grid.items.append({"id": &"gravemail", "n": 1234567890 if i == 10 else 1, "lv": i} if i % 2 == 0 else {})
		_grid.marks.append(["up", "down"][i / 2 % 2])
	_title.text = UiTheme.LETTERS
	_copper.text = UiTheme.LETTERS
	_waiting.text = UiTheme.LETTERS
	for l: Label in [_name, _kind, _stats, _change, _note, _problem, _purse, _news, _tip, _hint]:
		l.text = UiTheme.LETTERS
	for b: ActButton in [_act, _break, _smelt]:
		b.visible = true
		b.text = UiTheme.LETTERS
		b.sub = UiTheme.LETTERS
	_fit_card()
	_fit_shop()
	_grid.queue_redraw()
	_panel.visible = true
	_card.visible = true
	_shop.visible = true
	for i in UiTheme.WARM_FRAMES:
		await get_tree().process_frame
	if _warming:                             # opened for real in the meantime
		_end_warm()


func _end_warm() -> void:
	_warming = false
	_panel.visible = false
	_card.visible = false
	_shop.visible = false
	_act.sub = ""
	_news.text = ""
	UiTheme.ghost(_panel, false)
	UiTheme.ghost(_card, false)
	UiTheme.ghost(_shop, false)


## Only touches nothing else took get here. A quick tap on the world closes the window; steering leaves it open, so you
## can walk out of trouble while you look.
func _unhandled_input(e: InputEvent) -> void:
	if not is_open() or not e is InputEventScreenTouch:
		return
	var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * e.position
	if _outside.heard(e, at, covers(at)):
		close()


## You stepped up to a townsperson, or away: other buttons.
func _process(_delta: float) -> void:
	var p := state.player(me)
	if p and _in_reach(p) != _near:
		_refresh()


func _in_reach(p: PlayerModel) -> int:
	return int(Services.can_sell(state, p)) + 2 * int(Services.can_enchant(state, p)) + 4 * int(Services.can_smith(state, p)) + 8 * int(Services.can_buy_orb(state, p))


func _on_event(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	match kind:
		&"loot":
			_button.fresh = _button.fresh or not is_open()
			_refresh_soon()
		&"bags_changed", &"mob_killed", &"level_up", &"town_changed":    # a kill pays copper, a level gives health
			_refresh_soon()
		&"service", &"service_refused":
			if is_open():
				_news.text = TownWords.line(kind, d)
				if kind == &"service":
					_refresh_soon()
				elif _picked >= 0:
					_problem.text = _news.text
					_fit_card()
				else:
					_show_shop()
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
	_near = _in_reach(p)
	_grid.stars = p.keep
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
	var orbs := Bags.in_squares(p, &"orb1")
	_purse.text = "Orbs %d · Dust %d/%d" % [orbs, p.dust, TownData.shop().dustPerOrb] if orbs or p.dust or p.stone.orb or Services.can_buy_orb(state, p) else ""
	_copper.position = Vector2(UiTheme.PAD + 4, 30 if _purse.text == "" else 14)
	_total_values[0].text = "%d\n%s\n%s" % [int(p.max_hp()), _num(p.cls.armor_class + p.stat(&"armor_class")), _num(p.stat(&"stamina"))]
	_total_values[1].text = "%s\n%s\n%s%%" % [_num(p.stat(&"strength")), _num(p.stat(&"dexterity")), _num(Rules.crit_chance(p) * 100.0)]
	if _picked >= 0 and not is_same(_grid.items[_picked], _picked_entry):
		_picked = -1                       # what you were looking at has gone
	_show_card()


func _pick(i: int) -> void:
	if _breaking and i >= Gear.SLOTS.size():
		if not _grid.items[i].is_empty():
			service_pressed.emit(&"break_quick", i - Gear.SLOTS.size(), &"")
		return
	_breaking = false
	_news.text = ""
	_picked = -1 if i == _picked or _grid.items[i].is_empty() else i
	_picked_entry = _grid.items[_picked] if _picked >= 0 else {}
	_show_card()


var _acted := 0                   # when a button was last pressed (ms)


func _wear_or_off() -> void:
	if _picked < 0:
		return
	if _picked < Gear.SLOTS.size():
		unwear_pressed.emit(Gear.SLOTS[_picked])
	else:
		wear_pressed.emit(_picked - Gear.SLOTS.size())


## A service on what is picked, or on everything when nothing is.
func _ask(what: StringName) -> void:
	_problem.text = ""
	if _picked < 0:
		service_pressed.emit(what, -1, &"")
	elif _picked < Gear.SLOTS.size():
		service_pressed.emit(what, -1, Gear.SLOTS[_picked])
	else:
		service_pressed.emit(what, _picked - Gear.SLOTS.size(), &"")


func _is_starred() -> bool:
	return _picked >= 0 and state.player(me).keep.has(_picked_entry.get("id"))


func _switch_breaking() -> void:
	_breaking = not _breaking
	_news.text = ""
	_show_shop()


## Tells the game what is picked, once each time it changes.
func _tell() -> void:
	var now: StringName = &"" if _picked < 0 else Gear.SLOTS[_picked] if _picked < Gear.SLOTS.size() else _picked_entry.id
	if now != _told:
		_told = now
		picked.emit(now)


## What you can do here with all of it. Hidden when there is nothing.
func _show_shop() -> void:
	var p := state.player(me)
	var sh := TownData.shop()
	var marrow := Services.can_sell(state, p)
	var gems := Services.can_enchant(state, p)
	_tip.text = ""
	if Services.first_enchant(state, p):
		_tip.text = "Your first enchant\n1. Tap a piece of gear you are wearing (the squares on the left).\n2. Tap Enchant to +1. It costs 1 Enchant Orb and %d copper, and it never fails.\nEach step makes the item %d%% stronger, up to +%d." % [
			sh.enchFee[0], roundi(float(sh.enchStep) * 100.0), sh.enchMax]
	_got_it.visible = _tip.text != ""
	_hint.text = "Enchant at the gem cutter in Town 1." if not gems and Bags.in_squares(p, &"orb1") > 0 else ""
	_junk.visible = marrow
	var c := Services.junk_worth(p) if marrow else 0
	_junk.off = c == 0
	_junk.text = "Sell all junk" if c > 0 else "No junk to sell"
	_junk.sub = "%d copper" % c if c > 0 else ""
	_smelt.visible = Services.can_smith(state, p)
	var got := Services.smelt_worth(p) if _smelt.visible else {"n": 0}
	_smelt.off = got.n == 0
	_smelt.text = "Smelt blues and pinks (%d)" % got.n if got.n > 0 else "No blues or pinks to smelt"
	_smelt.sub = "%d dust + %d copper" % [got.dust, got.copper] if got.n > 0 else ""
	_make.visible = p.dust >= int(sh.dustPerOrb)
	_buy.visible = Services.can_buy_orb(state, p)
	_mode.visible = p.stone.orb > 0
	_mode.main = _breaking
	_mode.text = "Tap gear to break down" if _breaking else "Break down gear"
	_mode.sub = "Done" if _breaking else ""
	_auto.visible = p.stone.orb > 0
	_auto.sub = TownWords.AUTO[p.auto_dust]
	_shop.visible = _picked < 0 and (_news.text != "" or _tip.text != "" or _hint.text != "" or _shop_buttons.any(func(b: ActButton) -> bool: return b.visible))
	_fit_shop()


func _show_card() -> void:
	_grid.picked = _picked
	_grid.queue_redraw()
	_card.visible = _picked >= 0
	_tell()
	_show_shop()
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
	var e: int = b.get("e", 0)
	var starred := p.keep.has(id)
	_name.text = TownWords.named(id, e) + ("" if n == 1 else " ×%d" % n)
	_name.add_theme_color_override("font_color", UiTheme.rarity_color(it.rarity) if it else UiTheme.INK)
	_stats.text = _words(Gear.item_stats(b))
	_change.text = ""
	_problem.text = ""
	for button in _card_buttons:
		button.visible = false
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
		if starred and not worn_now:
			note.append("Starred: kept safe from selling, breaking down and auto dust.")
		_act.main = not worn_now
		if worn_now:
			_act.visible = true
			_act.text = "Take off"
			_enchant_button(p, e, note)
		elif it.slot != &"":
			_act.visible = Gear.can_wear(p, id)
			_act.text = "Equip"
			if _act.visible:
				_compare(p, b, it.slot)
			else:
				_problem.text = "Your class can't use this."
			_move_button(p, b, note)
		_sell.visible = not worn_now and Services.can_sell(state, p) and not (it.slot != &"" and starred)
		_star.visible = it.slot != &""
		_star.text = "Unstar" if starred else "Star"
		_break.visible = not worn_now and it.slot != &"" and not starred
		_destroy.visible = not worn_now and it.slot == &""
		if _break.visible:
			var smith := Services.smith_for(b) if Services.can_smith(state, p) else {}
			_break.text = "Break down" if smith.is_empty() else "Smelt"
			_break.sub = "%d dust" % Services.dust_for(b) if smith.is_empty() else "%d dust + %d copper" % [smith.dust, smith.copper]
	_kind.text = " · ".join(kind)
	_note.text = "\n".join(note)
	_fit_card()


## One orb and a fee that grows with each step; only by the gem cutter.
func _enchant_button(p: PlayerModel, e: int, note: Array[String]) -> void:
	var top_e := int(TownData.shop().enchMax)
	if e >= top_e:
		_enchant.visible = true
		_enchant.off = true
		_enchant.text = "+%d (max)" % top_e
		_enchant.sub = ""
	elif Services.can_enchant(state, p):
		var fee := Services.enchant_fee(p, e)
		_enchant.visible = true
		_enchant.off = false
		_enchant.text = "Enchant to +%d" % (e + 1)
		_enchant.sub = "1 orb + %d copper" % fee if fee > 0 else "1 orb, no charge"
	elif Bags.in_squares(p, &"orb1") > 0:
		note.append("Enchant it at the gem cutter in Town 1.")


## So a new drop never feels like losing your +4.
func _move_button(p: PlayerModel, b: Dictionary, note: Array[String]) -> void:
	var fee := Services.move_fee(p, b)
	if fee < 0 or not Gear.can_wear(p, b.id):
		return
	var e: int = p.worn[Bags.item(b.id).slot].e
	if Services.can_enchant(state, p):
		_move.visible = true
		_move.text = "Equip with +%d" % e
		_move.sub = "%d copper" % fee
	else:
		note.append("At the gem cutter you can move your +%d onto this." % e)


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
	_change.text = "%s %s%s" % [than, TownWords.named(old.id, old.get("e", 0)), ":\n" + words if words != "" else "."]
	_change.add_theme_color_override("font_color", {"up": UiTheme.BETTER, "down": UiTheme.WARN}.get(mark, UiTheme.INK))


## The card is as tall as its words need, its buttons in a row at its foot, and stands on the window's top edge.
func _fit_card() -> void:
	_fit(_card, [_name, _kind, _stats, _change, _note, _problem], _card_buttons)


func _fit_shop() -> void:
	_fit(_shop, [_news, _tip, _hint], _shop_buttons)


func _fit(plate: Control, words: Array[Label], buttons: Array[ActButton]) -> void:
	var pad := UiTheme.PAD
	var y := UiTheme.stack(words, Vector2(pad + 4, 12), plate.size.x - pad * 2 - 8, 5)
	var h := ActButton.flow(buttons, Vector2(pad, y + 5 if y > 12.0 else pad), plate.size.x - pad * 2)
	plate.size.y = (y + 5 if y > 12.0 else pad) + (h + pad if h > 0.0 else 4.0)
	plate.queue_redraw()
	_place_card()


func _place_card() -> void:
	for c: Control in [_card, _shop]:
		c.position = _panel.position - Vector2(0, c.size.y + 6)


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
	var stars: Dictionary = {}             # item kinds with a star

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
					draw_string(font, r.position + Vector2(0, r.size.y / 2.0 + 6), names[i], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, UiTheme.IRON.lightened(0.2))
				continue
			var n: int = items[i].get("n", 1)
			var lv: int = items[i].get("lv", 0)
			if lv > 0:
				UiTheme.draw_text(self, str(mini(lv, Gear.CAP)), r.position + Vector2(9, 25), UiTheme.SMALL, UiTheme.DIM)
			if n > 1:
				var w := UiTheme.text_width(self, str(n), UiTheme.BODY)
				UiTheme.draw_text(self, str(n), r.end - Vector2(w + 9, 10), UiTheme.BODY, UiTheme.INK)
			var e: int = items[i].get("e", 0)
			if e > 0:                      # it glows from +3, stronger at +5
				var teal := UiTheme.rarity_color(&"orb")
				var spot_at := r.end - Vector2(UiTheme.text_width(self, "+%d" % e, UiTheme.BODY) + 9, 10)
				if e >= 3:
					draw_string_outline(font, spot_at, "+%d" % e, HORIZONTAL_ALIGNMENT_LEFT, -1, UiTheme.BODY, 14, Color(teal, 0.75 if e >= 5 else 0.35))
				UiTheme.draw_text(self, "+%d" % e, spot_at, UiTheme.BODY, teal)
			if stars.has(items[i].id):
				_draw_star(Vector2(r.position.x + 18, r.end.y - 18))
		for i in bare:
			draw_multiline_string(font, rects[i].position + Vector2(5, 34), UiTheme.item_name(items[i].id),
				HORIZONTAL_ALIGNMENT_CENTER, rects[i].size.x - 10, 18, 3, UiTheme.INK)

	func _draw_star(c: Vector2) -> void:
		for part: Array in [[13.0, Color.BLACK], [9.0, UiTheme.FRESH]]:
			var pts := PackedVector2Array()
			for k in 10:
				pts.append(c + Vector2.UP.rotated(k * PI / 5.0) * (part[0] if k % 2 == 0 else part[0] * 0.45))
			draw_colored_polygon(pts, part[1])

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
