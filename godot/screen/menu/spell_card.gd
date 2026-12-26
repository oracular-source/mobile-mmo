class_name SpellCard
extends UiWindow
## Exactly what a spell does, at your level with your gear on (js/ui.js openSpellCard): over the Menu, closed by x or a tap
## beside it. The words and numbers are SpellInfo's; both sides of its skill choices are under them.

const TOP := 186.0                       # stays under your health and your target's

var _id := &""
var _fork: ForkDef                       # one side of a choice instead of a spell of yours
var _side: ForkOptionDef


func _build() -> void:
	panel_w = 662.0
	fits = true


func show_spell(id: StringName) -> void:
	_id = id
	_fork = null
	_side = null
	_show()


func show_side(f: ForkDef, o: ForkOptionDef) -> void:
	_id = f.ability_id
	_fork = f
	_side = o
	_show()


func _show() -> void:
	var was := is_open()
	open()
	if was:                              # another spell, another height
		layout(size)


func layout(page_size: Vector2) -> void:
	panel_h = page_size.y - TOP - 11.0
	super(page_size)


## In the middle of what is left under the frames.
func _stand(room: float) -> void:
	super(room)
	if Pc.on:                            # beside the Menu, which stays in use
		_panel.position = Vector2(size.x - Pc.EDGE - 697.0 - 11.0 - panel_w, Pc.WIN_Y)
		return
	_panel.position.y = roundf(TOP + (size.y - 11.0 - TOP - _panel.size.y) / 2.0)


func _heard(kind: StringName, d: Dictionary) -> void:
	super(kind, d)
	if kind in [&"level_up", &"fork_picked", &"worn_changed"]:
		stale()


func _heads() -> void:
	super()
	if _title:
		_title.position.x = SIDE + 46.0


func _draw_panel() -> void:
	super()
	var a := state.player(me).ability(_id)
	if a:
		SpellChip.spell_pic(_panel, a, Vector2(SIDE + 18, 54), 38.0)


func _fill(top: bool) -> void:
	var p := state.player(me)
	var a := p.ability(_id) if p else null
	if a == null:
		return
	var pg := UiPage.new(scroll)
	pg.width = panel_w - SIDE - RIGHT
	var lv := maxi(p.lvl, a.level)
	title = a.display_name
	var tag := "%s · learned at level %d" % [a.tag, a.level]
	if _side:
		a = SpellInfo.with_side(p, _fork, _side)
		lv = maxi(lv, _fork.level)
		title = _side.display_name
		tag += " · level %d choice for %s" % [_fork.level, a.display_name]
	elif Loadout.fork_name(p, _id) != "":
		tag += " · your choice: " + Loadout.fork_name(p, _id)
	pg.text(tag, 21, Color("#9a9a9a"), 8.0)
	if _side:
		pg.text(_side.description, 26, Color("#e6e6e6"), 6.0)
		var changes := SpellInfo.changes(state, p, _fork, _side, lv)
		if not changes.is_empty():
			pg.head("Changes from " + a.display_name)
			_table(pg, changes)
	var i := SpellInfo.new(state, p, a, lv)
	pg.text(_plain(i.what), 26, Color("#e6e6e6"), 12.0)
	_table(pg, i.rows)
	var rules := (i.rules + i.common).map(_plain)
	if not rules.is_empty():
		pg.head("Rules")
		pg.add(UiRows.points(rules, Color("#d6d6d6")).fit(pg.width))
	if _side == null:
		for f in p.cls.forks:
			if f.ability_id == _id:
				_choice(pg, p, f, maxi(lv, f.level))
	pg.y += 6.0
	pg.text("Unlocks at level %d: numbers shown for level %d." % [lv, lv] if lv > p.lvl else
		"Numbers for level %d%s" % [lv, " (no gear on)." if p.worn.is_empty() else " with your gear."], 22)
	pg.done(top)
	_panel.queue_redraw()


## Both sides of a choice, what each changes; the one you took has a gold edge.
func _choice(pg: UiPage, p: PlayerModel, f: ForkDef, lv: int) -> void:
	pg.head("Level %d choice" % f.level)
	for o in f.options:
		var yours := p.lvl >= f.level and Loadout.fork_side(p, f.level) == o.id
		var box := Control.new()
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var words := UiTheme.label(box, 22, UiTheme.FRESH)
		var says := UiTheme.label(box, 22, Color("#cccccc"), true)
		words.text = o.display_name + (" (yours)" if yours else "")
		says.text = o.description
		var y := UiTheme.stack([words, says] as Array[Label], Vector2(14, 10), pg.width - 28.0, 2.0)
		var rows := UiRows.new(_plain_rows(SpellInfo.changes(state, p, f, o, lv))).fit(pg.width - 28.0)
		rows.position = Vector2(14, y + 2.0)
		box.add_child(rows)
		var edge := Color("#c9a227") if yours else UiTheme.IRON
		box.draw.connect(func() -> void: box.draw_style_box(UiTheme.box(Color.TRANSPARENT, edge), Rect2(Vector2.ZERO, box.size)))
		pg.add(box, y + rows.size.y + 10.0, 12.0)


func _table(pg: UiPage, rows: Array) -> void:
	pg.add(UiRows.new(_plain_rows(rows)).fit(pg.width))


## The game's own letters have no arrow.
static func _plain(t: String) -> String:
	return t.replace("→", ">")


static func _plain_rows(rows: Array) -> Array:
	return rows.map(func(r: Array) -> Array: return [r[0], _plain(r[1])])
