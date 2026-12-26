class_name BagsWindow
extends UiWindow
## Gear & bags, Bank and Journal in one window (js/ui.js renderChar, css/bags.css): it fills the screen under the top frames, so your
## health stays in sight while you sort your gear. This file owns the tabs, what is picked, the card at the foot and every request to
## the rules; the pages are gear_page.gd, bank_page.gd and journal_page.gd. hud_windows.gd knows it under its three tabs' names.
## On a PC it's a panel under the minimap, only as tall as what's in it; the card stands beside it, never over the bags, and the item
## under the mouse shows its own with what you wear in that place under it (js/pc.js).
## Opened from your portrait; the townsfolk open the tab they need. The wizard's tour asks it `spot(what)`.

signal wear_pressed(square: int)
signal unwear_pressed(slot: StringName)
signal service_pressed(what: StringName, square: int, slot: StringName)   # Intent.service
signal turned(tab: StringName)           # another tab while it is open

const TABS := [[&"bags", "Gear & bags"], [&"bank", "Bank"], [&"journal", "Journal"]]
const TOP := 217.0                       # page px: under the frames and the quest line
const TWICE_MS := 500                    # buttons change under your thumb, so a quick double tap must not press the next one
const FOOT := 18.0
const CARD_W := 506.0                    # PC: css #cdet, 270 wide
const CARD_GAP := 11.0

var tab := &"bags"
var card := ItemCard.new()
var gear := GearPage.new()
var bank := BankPage.new()
var journal := JournalPage.new()
var frames: Control                      # the top frames: your portrait opens this (hud.gd gives them; null = the button below)
var _button: BagButton
var _tabs := UiSeg.new(TABS, &"bags")
var _picked := -1                        # a square of the gear page: the worn slots first, then the bags
var _entry: Dictionary = {}              # what was in it
var _told := &""                         # the last `picked`
var _news := ["", UiTheme.INK]           # what just happened, shown where the card goes
var _breaking := false                   # tap gear to break it down
var _near := -1                          # who is in reach, as last drawn
var _acted := -TWICE_MS
var _tip := ItemCard.new()               # PC: the item under the mouse...
var _worn := ItemCard.new()              # ...and what you wear in its place
var _hover := -1
var _quick := false                      # done with a right-click: don't open its card after


func _build() -> void:
	side = 18.0
	top_y = TOP
	line_y = 108.0
	_top_h = 124.0
	_tabs.weights = [1.7, 1.0, 1.0]
	_tabs.quiet = true
	_tabs.picked.connect(func(v: Variant) -> void: turn_to(v))
	_panel.add_child(_tabs)
	_panel.add_child(card)
	for c: ItemCard in [_tip, _worn]:
		c.visible = false
		c.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED
		_panel.add_child(c)
	for c: Control in [gear, bank, journal]:
		scroll.content.add_child(c)
	gear.chosen.connect(_pick)
	gear.asked.connect(_ask_all)
	gear.squares.quick.connect(_quick_act)
	gear.squares.dropped.connect(_dropped)
	card.act.connect(_act)
	bank.moved.connect(func(what: StringName, square: int) -> void: service_pressed.emit(what, square, &""))
	journal.changed.connect(stale)
	state.events.listen(_noticed)


## The HUD's top frames, when there are any (hud.gd opens this from their portrait_pressed, and they show their own "something
## new" mark); without them a bag button stands in the corner.
func use_portrait(f: Control) -> void:
	frames = f
	if frames:
		return
	_button = BagButton.new()
	_button.size = Vector2(92, 92)
	_button.pressed.connect(toggle)
	add_child(_button)
	move_child(_button, 0)


func _heads() -> void:
	super()
	if _title:
		_shut.position = Vector2(panel_w - side - BTN, 14)
		_back.position = Vector2(side, 14)
		_tabs.position = Vector2(side + (BTN + 9.0 if _back.visible else 0.0), 14)
		_tabs.size = Vector2(_shut.position.x - 19.0 - _tabs.position.x, BTN)


func layout(page_size: Vector2) -> void:
	super(page_size)
	if _button:
		_button.position = Vector2(page_size.x - _button.size.x - 11, page_size.y - 146.0 - _button.size.y)


## Your portrait, or whoever opens it without saying more: always your gear.
func open() -> void:
	open_tab(&"bags")


func open_tab(which: StringName) -> void:
	var was := tab
	_forget()
	_tabs.turn_on(which)
	tab = which
	journal._open = []
	if is_open() and was != which:
		_fill(true)
		turned.emit(which)
		return
	super.open()
	_mark(false)
	if _button:
		_button.visible = false


func turn_to(which: StringName) -> void:
	if which != tab:
		open_tab(which)


func close() -> void:
	if not is_open():
		return
	_breaking = false
	_forget()
	if _button:
		_button.visible = true
	super()


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


func covers(p: Vector2) -> bool:
	if Pc.on and is_open() and card.visible and Rect2(_panel.position + card.position, card.size).has_point(p):
		return true
	return super(p) or not is_open() and _button != null and Rect2(_button.position, _button.size).has_point(p)


func set_me(id: int) -> void:
	super(id)
	_mark(false)


func _forget() -> void:
	_picked = -1
	_entry = {}
	_told = &""
	_news[0] = ""
	bank.why = ""


## Something new is inside until you look (the wizard points it out on his tour).
func mark_new() -> void:
	_mark(not is_open())


func _mark(on: bool) -> void:
	if _button:
		_button.fresh = on


## Heard whether it's open or not.
func _noticed(kind: StringName, d: Dictionary) -> void:
	if d.get("player", -1) != me:
		return
	if kind == &"loot" and not is_open():
		mark_new()
	if _button and kind == &"bags_changed":
		_button.full = not state.player(me).over.is_empty()


func _heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	match kind:
		&"bags_changed", &"town_changed", &"level_up", &"mob_killed":      # a kill pays copper, a level gives health
			stale()
		&"service", &"service_refused":
			if tab == &"bank":
				bank.why = TownWords.refused(d) if kind == &"service_refused" else ""
			elif kind == &"service_refused" and _picked >= 0:
				card.why.text = TownWords.refused(d)
				_place_card(false)
				return
			else:
				_news = [TownWords.line(kind, d), UiTheme.INK if kind == &"service" else UiTheme.WARN]
			stale()
		&"worn_changed":                   # the card follows the piece you just put on; taking one off leaves nothing to look at
			_picked = Gear.SLOTS.find(d.slot) if d.id != &"" and tab == &"bags" and not _quick else -1
			_quick = false
			_entry = state.player(me).worn.get(d.slot, {})
			_news[0] = ""
			stale()
		&"cast_failed":
			if d.get("why", &"") == &"bags_full" and _picked >= 0:
				card.why.text = "Your bags are full, so it has nowhere to go."
				_place_card(false)
			elif d.get("why", &"") == &"bags_full" and tab == &"bags":      # a right-click, no card open
				_news = ["Your bags are full, so it has nowhere to go.", UiTheme.WARN]
				stale()


## You stepped up to a townsperson, or away: other buttons.
func _watch(_delta: float) -> void:
	var p := state.player(me)
	if p and _in_reach(p) != _near:
		stale()
	if Pc.on:
		_point()


func _in_reach(p: PlayerModel) -> int:
	return int(Services.can_sell(state, p)) + 2 * int(Services.can_enchant(state, p)) + 4 * int(Services.can_smith(state, p)) + 8 * int(Services.can_buy_orb(state, p)) + 16 * int(Services.at_bank(state, p))


func _fill(top_again: bool) -> void:
	var p := state.player(me)
	if p == null:
		return
	_near = _in_reach(p)
	gear.visible = tab == &"bags"
	bank.visible = tab == &"bank"
	journal.visible = tab == &"journal"
	var w := scroll.size.x - UiScroll.BAR - 9.0
	var h := 0.0
	match tab:
		&"bags":
			h = gear.refresh(state, p, w, size.y, _breaking)
			if _picked >= 0 and not is_same(gear.squares.items[_picked], _entry):
				_picked = -1               # what you were looking at has gone
			gear.squares.picked = _picked
		&"bank":
			h = bank.refresh(state, p, w, size.y)
		&"journal":
			h = journal.refresh(state, p, w)
	scroll.tall = h
	card.visible = false
	if _warming:
		card.show_letters()
		card.visible = true
	elif tab == &"bags" and _picked >= 0:
		card.show_item(state, p, _entry, Gear.SLOTS[_picked] if _picked < Gear.SLOTS.size() else &"")
		card.visible = true
	elif tab == &"bags" and _news[0] != "":
		card.say(_news[0], _news[1])
		card.visible = true
	_place_card(top_again)
	_tell()
	_hover = -2                              # read again what is under the mouse


## The card stands on the foot of the window and the page above it makes room; the picked square stays in sight.
func _place_card(top_again: bool) -> void:
	if Pc.on:
		_place_pc(top_again)
		return
	var bottom := _panel_h() - FOOT
	var full := bottom - _top_h
	if card.visible:
		card.fit(panel_w - side * 2.0, full - 120.0)
		card.position = Vector2(side, bottom - card.size.y)
		full -= card.size.y + 15.0
	scroll.size.y = full
	scroll.fit(scroll.tall, top_again)
	if tab == &"bags" and _picked >= 0:
		var r := gear.squares.rects[_picked]
		scroll.show_part(r.position.y, r.size.y)


## PC: the panel as tall as its page, up to the spell bar; the card to its left.
func _place_pc(top_again: bool) -> void:
	_panel.size.y = minf(_panel_h(), _top_h + scroll.tall + FOOT)
	scroll.size.y = _panel.size.y - FOOT - _top_h
	scroll.fit(scroll.tall, top_again)
	if card.visible:
		card.fit(CARD_W, size.y - Pc.WIN_Y - Pc.WIN_FLOOR)
		card.position = Vector2(-CARD_GAP - CARD_W, 0)
	_panel.queue_redraw()


func _stand(room: float) -> void:
	super(room)
	if Pc.on:
		_place_pc(false)


## PC: which item the mouse is on, and its card.
func _point() -> void:
	var i := -1
	if tab == &"bags" and get_viewport().gui_get_hovered_control() == gear.squares and gear.squares._carry < 0:
		i = gear.squares.index_at(gear.squares.get_local_mouse_position())
		if i >= 0 and gear.squares.items[i].is_empty():
			i = -1
	if i == _hover:
		return
	_hover = i
	gear.squares.hover = i
	gear.squares.queue_redraw()
	_tip.visible = false
	_worn.visible = false
	var p := state.player(me)
	var on := i if i != _picked else -1          # the one you clicked already shows its card, with the buttons
	var from := on if on >= 0 else _picked
	if from < 0 or p == null or tab != &"bags":
		return
	var n := Gear.SLOTS.size()
	var b := gear.squares.items[from]
	var it := UiTheme.item(b.id)
	var slot: StringName = Gear.SLOTS[from] if from < n else &""
	if on >= 0:
		_tip.look(state, p, b, slot, "Right-click: take off · Drag to your bags" if slot != &"" else "Right-click: sell" if _quick_sells(p, b) \
			else "Right-click: equip · Drag onto its slot" if it and it.slot != &"" and Gear.can_wear(p, it.id) else "Click for options")
		_tip.fit(CARD_W)
		_tip.visible = true
	if slot == &"" and it and it.slot != &"" and p.worn.has(it.slot):
		_worn.look(state, p, p.worn[it.slot], it.slot, "", true)
		_worn.fit(CARD_W)
		_worn.visible = true
	# Under the clicked card if there is one, else level with the square; what you wear right under it.
	var tall := (_tip.size.y + CARD_GAP if _tip.visible else 0.0) + (_worn.size.y if _worn.visible else 0.0)
	var room := size.y - _panel.position.y - 8.0
	var x := -CARD_GAP - CARD_W
	var y := card.position.y + card.size.y + CARD_GAP if card.visible else (_panel.get_global_transform().affine_inverse() * (gear.squares.get_global_transform() * gear.squares.rects[from].position)).y
	if y + tall > room:
		if card.visible:                         # no room under it: a column further out
			x -= CARD_GAP + CARD_W
			y = 0.0
		else:
			y = maxf(8.0 - _panel.position.y, room - tall)
	_tip.position = Vector2(x, y)
	_worn.position = Vector2(x, y + (_tip.size.y + CARD_GAP if _tip.visible else 0.0))


## PC: right-click or double-click: wear it, take it off, or sell it while a shop is near.
func _quick_act(i: int) -> void:
	var p := state.player(me)
	var b := gear.squares.items[i]
	if p == null or b.is_empty() or _breaking or _twice():
		return
	var n := Gear.SLOTS.size()
	_picked = -1
	_entry = {}
	_news[0] = ""
	if i < n:
		_quick = true
		unwear_pressed.emit(Gear.SLOTS[i])
	elif _quick_sells(p, b):
		service_pressed.emit(&"sell", i - n, &"")
	elif UiTheme.item(b.id) and UiTheme.item(b.id).slot != &"" and Gear.can_wear(p, b.id):
		_quick = true
		wear_pressed.emit(i - n)
	_fill(false)


## At a shop: starred things and purples only go through the card's own Sell.
static func _can_go(p: PlayerModel, b: Dictionary) -> bool:
	return not p.keep.has(StringName(b.id)) and Bags.item(b.id).rarity != &"purple"


func _quick_sells(p: PlayerModel, b: Dictionary) -> bool:
	return Services.can_sell(state, p) and _can_go(p, b)


## PC: a piece dragged from your bags onto your gear, or off you onto the bags.
func _dropped(from: int, to: int) -> void:
	var n := Gear.SLOTS.size()
	if (from < n) == (to < n) or _breaking or _twice():
		return
	var p := state.player(me)
	var b := gear.squares.items[from]
	if from < n:
		unwear_pressed.emit(Gear.SLOTS[from])
	elif p and UiTheme.item(b.id) and UiTheme.item(b.id).slot != &"" and Gear.can_wear(p, b.id):
		wear_pressed.emit(from - n)


func _pick(i: int) -> void:
	var b := gear.squares.items[i]
	var worn := i < Gear.SLOTS.size()
	_news[0] = ""
	if _breaking and not worn:
		if not b.is_empty():
			service_pressed.emit(&"break_quick", i - Gear.SLOTS.size(), &"")
		return
	_breaking = false
	_picked = -1 if i == _picked or b.is_empty() else i
	_entry = b if _picked >= 0 else {}
	if worn and b.is_empty():
		_news = ["%s is empty. Equip something from your bags." % gear.squares.names[i], UiTheme.DIM]
	_fill(false)


## A quick second tap does nothing.
func _twice() -> bool:
	if Time.get_ticks_msec() - _acted < TWICE_MS:
		return true
	_acted = Time.get_ticks_msec()
	return false


func _act(what: StringName) -> void:
	if _picked < 0 or _twice():
		return
	_quick = false
	var worn := _picked < Gear.SLOTS.size()
	var slot: StringName = Gear.SLOTS[_picked] if worn else &""
	var square := -1 if worn else _picked - Gear.SLOTS.size()
	card.why.text = ""
	match what:
		&"wear":
			wear_pressed.emit(square)
		&"unwear":
			unwear_pressed.emit(slot)
		_:
			service_pressed.emit(what, square, slot)


## The buttons under the squares: for all of it.
func _ask_all(what: StringName) -> void:
	if _twice():
		return
	if what == &"mode":
		_breaking = not _breaking
		_picked = -1
		_news[0] = ""
		_fill(false)
	else:
		service_pressed.emit(what, -1, &"")


## Tells the game what is picked, once each time it changes.
func _tell() -> void:
	if _warming:
		return
	var now: StringName = &"" if _picked < 0 else Gear.SLOTS[_picked] if _picked < Gear.SLOTS.size() else StringName(_entry.id)
	if now != _told:
		_told = now
		picked.emit(now)


## The window's top edge (page px), for whoever speaks above it.
func top() -> float:
	return _panel.position.y


## Where to tap (page px), for the tour's glow; an empty Rect2 = not on screen right now.
##   portrait (whatever opens your gear from here), close, bag:<item id>, worn:<slot>, bank:<item id>, wear, enchant
func spot(what: StringName) -> Rect2:
	var parts := String(what).split(":")
	if what == &"portrait":
		if is_open():
			return Rect2() if tab == &"bags" else _on_page(_tabs, _tabs.box(0))
		return frames.call(&"portrait_rect") if frames else Rect2(_button.position, _button.size) if _button else Rect2()
	if not is_open():
		return Rect2()
	match parts[0]:
		"close":
			return _on_page(_shut, Rect2(Vector2.ZERO, _shut.size))
		"wear":
			return _button_spot(card.wear) if card.wear.main else Rect2()
		"enchant":
			return _button_spot(card.enchant)
		"worn":
			return _square_spot(gear.squares, Gear.SLOTS.find(StringName(parts[1]))) if tab == &"bags" else Rect2()
		"bag", "bank":
			var on := gear.squares if tab == &"bags" else bank.squares
			var from := Gear.SLOTS.size() if tab == &"bags" else Bags.BANK_SIZE if parts[0] == "bag" else 0
			for i in range(from, on.items.size()):
				if on.items[i].get("id", &"") == StringName(parts[1]) and (parts[0] == "bag" or tab == &"bank" and i < Bags.BANK_SIZE):
					return _square_spot(on, i)
	return Rect2()


func _button_spot(b: Control) -> Rect2:
	return _on_page(b, Rect2(Vector2.ZERO, b.size)) if b.is_visible_in_tree() else Rect2()


func _square_spot(on: BagSquares, i: int) -> Rect2:
	return _on_page(on, on.rects[i]).intersection(_on_page(scroll, Rect2(Vector2.ZERO, scroll.size))) if i >= 0 else Rect2()


func _on_page(c: Control, r: Rect2) -> Rect2:
	return get_global_transform().affine_inverse() * (c.get_global_transform() * r)


func warm() -> void:
	UiTheme.warm_items()
	await super()
