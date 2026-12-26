class_name MenuWindow
extends UiWindow
## The Menu (js/ui.js "Menu pages", css/menu.css): one window whose page changes. Home has four big buttons and Group; Bags, the
## map and quests are windows of their own that come back here. A skill choice that waits opens it on Skill choices.
## Asks for things with signals (the input router and hud.gd join them up); the spell card is a window of its own on top.

signal slot_picked(slot: int, id: StringName)          # put this spell on that button
signal fork_pressed(level: int, side: StringName)
signal arrange_pressed                                  # the Menu has closed: arrange the buttons on screen
signal go_out(window: StringName, page: StringName)     # open that window; its Back arrow returns to this page

const PAGES := {&"home": ["Menu", &""], &"spells": ["Spells", &"home"], &"skills": ["Spells", &"home"], &"maps": ["Map & Quests", &"home"],
	&"group": ["Group", &"home"], &"settings": ["Settings", &"home"], &"help": ["Help", &"settings"]}    # title, where Back goes
const TABS := [[&"spells", "Spells"], [&"skills", "Skill choices"]]
const HINT_Y := HEAD + UiSeg.H + 14.0
const LIST_Y := HINT_Y + 44.0
const LIST_W := 443.0                                   # the spell list and its scroll mark; the bar's copy stands beside it
const SETTINGS_PAGE := "res://screen/settings/settings_page.gd"

var page := &"home"
var party: Party                                        # playing together (net/party.gd); slice.gd hands it over
var card := SpellCard.new()
var _tabs := UiSeg.new(TABS, &"spells")
var _hint: Label
var _bar := BarCopy.new()
var _ghost := Control.new()                             # the spell hanging on your finger
var _picked := &""                                      # tapped, waits for a slot
var _carry := &""
var _by_fire := false


func _build() -> void:
	fits = true
	if party:
		party.changed.connect(func() -> void:
			if page in [&"group", &"home"]:
				stale())
	_tabs.position = Vector2(SIDE, HEAD)
	_tabs.size = Vector2(panel_w - SIDE - RIGHT, UiSeg.H)
	_tabs.picked.connect(func(to: StringName) -> void: go(to))
	_panel.add_child(_tabs)
	_hint = UiTheme.label(_panel, 22, UiTheme.DIM)
	_hint.position = Vector2(SIDE, HINT_Y)
	_panel.add_child(_bar)
	_bar.slot_tapped.connect(_slot_tapped)
	_bar.lifted.connect(_lift)
	_bar.carried.connect(_carried)
	_bar.dropped.connect(_drop)
	card.settings = settings
	add_child(card)
	card.setup(state, me)
	card.opened.connect(func() -> void:
		if not Pc.on:
			_panel.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_DISABLED)   # it covers the page, as on the web
	card.closed.connect(func() -> void: _panel.mouse_behavior_recursive = Control.MOUSE_BEHAVIOR_INHERITED)
	_ghost.size = Vector2(94, 79)
	_ghost.visible = false
	_ghost.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ghost.draw.connect(func() -> void:
		var a := state.player(me).ability(_carry)
		if a:
			_ghost.draw_style_box(UiTheme.box(UiTheme.BUTTON, UiTheme.FRESH), Rect2(Vector2.ZERO, _ghost.size))
			BarCopy.draw_small(_ghost, a))
	add_child(_ghost)
	_dress()

var only := &""


func open() -> void:
	if not is_open():
		page = &"skills" if Loadout.fork_due(state.player(me)) else &"home"
		_dress()
	super()
	_turned()


## Opens it, or turns it, to a page.
func open_at(to: StringName) -> void:
	open()
	go(to)


func go(to: StringName) -> void:
	page = to if PAGES.has(to) else &"home"
	if Pc.on:
		card.close()
	_dress()
	_fill(true)
	layout(size)


func close() -> void:
	card.close()
	_put_down()
	super()


func set_me(id: int) -> void:
	super(id)
	card.set_me(id)


func layout(page_size: Vector2) -> void:
	super(page_size)
	card.layout(page_size)


func covers(p: Vector2) -> bool:
	return super(p) or card.covers(p)


## Every page once, so no page writes its first letters while you look at it.
func warm() -> void:
	if _panel.visible:
		return
	_warming = true
	UiTheme.ghost(self, true)
	_panel.visible = true
	for to: StringName in PAGES:
		if not _warming:                                # opened for real meanwhile
			return
		page = to
		_dress()
		_fill(true)
		await get_tree().process_frame
	if _warming:
		_end_warm()
		card._id = state.player(me).loadout[0]
		card.warm()


## The spell card has the first word: a tap beside it closes only the card.
func _unhandled_input(e: InputEvent) -> void:
	if not card.is_open():
		super(e)


func _heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if kind in [&"level_up", &"fork_picked", &"fork_refused", &"bar_changed", &"quest_changed", &"stone_given", &"area_changed"]:
		stale()


func _watch(_delta: float) -> void:
	if page == &"skills" and Loadout.near_fire(state, state.player(me)) != _by_fire:
		stale()


# ---------- The pages ----------

## What belongs to a page besides what slides: title, Back, tabs, the bar's copy.
## The page the Back arrow goes to. only: the one page (and what's under it) it was opened for, from the start screen.
func _up() -> StringName:
	if only != &"":
		return only if page != only else &""
	return PAGES[page][1]


func _dress() -> void:
	var up := _up()
	title = PAGES[page][0]
	back_to(go.bind(up) if up != &"" else Callable())
	var spells := page == &"spells"
	_tabs.visible = spells or page == &"skills"
	_tabs.turn_on(page)
	_hint.visible = spells
	_bar.visible = spells
	_top_h = LIST_Y if spells else HEAD + UiSeg.H + 12.0 if _tabs.visible else HEAD
	_picked = &""
	_put_down()


## Closing takes the Back arrow away; opening on a page below Home wants it again.
func _turned() -> void:
	var up := _up()
	back_to(go.bind(up) if up != &"" else Callable())


func _place_scroll(room: float) -> void:
	super(room)
	if page == &"spells":
		var left: bool = settings != null and settings.at(&"left")          # the bar's copy stands where your spell hand is
		scroll.size.x = LIST_W
		scroll.position.x = SIDE + (BarCopy.WIDE + 16.0 if left else 0.0)
		_bar.position = Vector2(SIDE if left else panel_w - RIGHT - BarCopy.WIDE, LIST_Y)


func _fill(top: bool) -> void:
	var p := state.player(me)
	if p == null or _carry != &"":                       # written again when you let go
		return
	_tabs.due = 1 if Loadout.fork_due(p) and page != &"skills" else -1
	var pg := UiPage.new(scroll)
	match page:
		&"spells": _spells(pg, p)
		&"skills": _skills(pg, p)
		&"maps": _maps(pg, p)
		&"group": GroupPage.fill(self, pg)
		&"settings": _settings(pg)
		&"help":
			var words := UiRows.points(HelpWords.lines(), Color("#cfcac0"))
			words.font_size = 25
			pg.add(words.fit(pg.width))
		_: _home(pg, p)
	pg.done(top)
	if page == &"spells":
		scroll.fit(maxf(scroll.tall, BarCopy.HIGH), top)


func _tiles(pg: UiPage, all: Array) -> void:
	var w := (pg.width - 15.0) / 2.0
	for i in all.size():
		var t: MenuTile = all[i]
		scroll.content.add_child(t)
		t.size.x = w
		t.position = Vector2((w + 15.0) * (i % 2), pg.y)
		if i % 2 == 1 or i == all.size() - 1:
			pg.y += MenuTile.HIGH + 15.0


func _tile(label: String, icon: String, tint: String, press: Callable, sub := "", off := false) -> MenuTile:
	var t := MenuTile.new(label, icon, Color(tint), sub)
	t.off = off
	t.pressed.connect(press)
	return t


func _home(pg: UiPage, p: PlayerModel) -> void:
	var spells := _tile("Spells", "m_book", "#9a8f78", func() -> void: go(&"spells"))
	spells.due = Loadout.fork_due(p) != null
	_tiles(pg, [spells,
		_tile("Bags & Gear", "m_bag", "#8f6c48", go_out.emit.bind(&"bags", &"home")),
		_tile("Map & Quests", "m_map", "#a08f66", func() -> void: go(&"maps")),
		_tile("Settings", "m_gear", "#85858f", func() -> void: go(&"settings"))])
	var group := MenuTile.new("Group", "", Color.WHITE, _group_words())
	group.pressed.connect(func() -> void: go(&"group"))
	pg.add(group, MenuTile.SLIM, 0.0)


func _group_words() -> String:
	if party == null or party.now == Party.OFF:
		return "Test: two phones"
	return "Playing together" if party.now == Party.ON else "Code %s" % party.code if party.now == Party.WAITING else "Linking..."


func _maps(pg: UiPage, p: PlayerModel) -> void:
	var here := not Places.of(state.map.id).is_empty()
	var quest := Quests.goal(p)
	_tiles(pg, [_tile("Map", "m_map", "#a08f66", go_out.emit.bind(&"map", &"maps"), state.map.display_name if here else "No map here", not here),
		_tile("Quests", "m_scroll", "#a89a7c", go_out.emit.bind(&"stone", &"maps"), quest if quest != "" else "The wizard in town gives you one", quest == "")])


func _settings(pg: UiPage) -> void:
	if ResourceLoader.exists(SETTINGS_PAGE):
		load(SETTINGS_PAGE).call(&"fill", self, pg)
		return
	pg.text("The settings page isn't here yet.")
	pg.button("Help", func() -> void: go(&"help"))


# ---------- Spells ----------

func _spells(pg: UiPage, p: PlayerModel) -> void:
	for a in p.cls.abilities:
		if p.lvl < a.level:                              # no peeking at spells you haven't learned
			continue
		var now := p.ability(a.id)
		var c := SpellChip.new(now, Loadout.fork_name(p, a.id), Rules.mana_cost(state.tuning, p.cls, now, p.lvl), _picked == a.id, pg.width)
		c.tapped.connect(_pick.bind(a.id))
		c.lifted.connect(func(at: Vector2) -> void: _lift(a.id, at))
		c.carried.connect(_carried)
		c.dropped.connect(_drop)
		c.details.connect(func() -> void: card.show_spell(a.id))
		pg.add(c)
	pg.y += 2.0
	var arrange := pg.button("Arrange buttons on screen", func() -> void:
		close()
		arrange_pressed.emit(), false, 75.0)
	arrange.font_size = 22
	_bar.show_bar(p, _picked)
	_say_hint(p)


func _say_hint(p: PlayerModel) -> void:
	var a := p.ability(_picked)
	_hint.text = Pc.words("Now tap a slot for %s." % a.display_name if a else "Tap a spell, then tap a slot. Or drag it across.")
	_hint.add_theme_color_override("font_color", UiTheme.FRESH if a else UiTheme.DIM)


func _pick(id: StringName) -> void:
	_picked = &"" if _picked == id else id
	stale()


func _slot_tapped(i: int) -> void:
	var p := state.player(me)
	if _picked != &"":
		slot_picked.emit(i, _picked)
		_picked = &""
		stale()
	elif p.loadout[i] != &"":
		_pick(p.loadout[i])


func _lift(id: StringName, at: Vector2) -> void:
	_carry = id
	_ghost.visible = true
	_ghost.queue_redraw()
	_carried(at)


func _carried(at: Vector2) -> void:
	_ghost.position = get_global_transform().affine_inverse() * at - _ghost.size / 2.0
	_bar.over(at)


func _drop(at: Vector2) -> void:
	var i := _bar.over(at)
	var id := _carry
	_put_down()
	if i >= 0 and id != &"":
		slot_picked.emit(i, id)
		_picked = &""
	stale()


func _put_down() -> void:
	_carry = &""
	_ghost.visible = false
	_bar.over(Vector2.INF)


# ---------- Skill choices ----------

func _skills(pg: UiPage, p: PlayerModel) -> void:
	_by_fire = Loadout.near_fire(state, p)
	var due := Loadout.fork_due(p)
	var open := p.cls.forks.filter(func(f: ForkDef) -> bool: return p.lvl >= p.cls.ability(f.ability_id).level)   # its spell isn't learned: hidden
	if open.is_empty():
		pg.text("No skill choices for this class yet." if p.cls.forks.is_empty() else "Skill choices open up from level %d." % p.cls.forks[0].level, 22)
		return
	if due:
		pg.text("New at level %d: pick one version of %s." % [due.level, p.cls.ability(due.ability_id).display_name], 26, UiTheme.FRESH, 0.0)
	else:
		pg.text("You are by a campfire: tap the other version to swap." if _by_fire else "To change a choice, stand by any campfire.", 22, UiTheme.DIM, 0.0)
	for f: ForkDef in open:
		_choice(pg, p, f)


func _choice(pg: UiPage, p: PlayerModel, f: ForkDef) -> void:
	pg.y += 24.0
	var words := UiTheme.label(scroll.content, 24, UiTheme.DIM)
	words.text = "Level %d · %s" % [f.level, p.cls.ability(f.ability_id).display_name]
	words.position = Vector2(0, pg.y + 7.0)
	var more := UiTheme.TouchButton.new()
	more.text = "details"
	more.font_size = 21
	more.pressed.connect(func() -> void: card.show_spell(f.ability_id))
	scroll.content.add_child(more)
	more.position = Vector2(UiTheme.text_width(self, words.text, 24) + 18.0, pg.y)
	more.size = ForkCard.DETAILS
	pg.y += ForkCard.DETAILS.y + 8.0
	var w := (pg.width - 11.0) / f.options.size()
	var tall := 0.0
	var cards: Array[ForkCard] = []
	for o in f.options:
		var c := ForkCard.new(o, Loadout.fork_side(p, f.level) == o.id, p.lvl < f.level, w)
		c.position = Vector2((w + 11.0) * cards.size(), pg.y)
		c.pressed.connect(func() -> void: fork_pressed.emit(f.level, o.id))
		c.details.connect(func() -> void: card.show_side(f, o))
		scroll.content.add_child(c)
		cards.append(c)
		tall = maxf(tall, c.size.y)
	for c in cards:
		c.size.y = tall
	pg.y += tall + 6.0
	if p.lvl < f.level:
		pg.text("Unlocks at level %d." % f.level, 22)
