class_name JournalPage
extends TapArea
## The Journal (js/ui.js renderChar, tab journal): every named, boss and rare by area, slain or not, with what each can drop for
## you: found ones bright with a tick, the rest dim. Tap one for its card. Under them, every other creature you have killed. The
## facts are rules/journal.gd; written out once per refresh, then only drawn.

signal changed                           # another card: the window writes the page again

const SMALL := 22
const INDENT := 19.0
const FOUND := Color("#7dffa6")

var card := ItemCard.new()
var _words: Array = []                   # [spot, text, size, colour, right edge or 0]
var _lines: Array[float] = []
var _items: Array = []                   # [rect, monster, item, found]
var _open := []                          # [monster, item]


func _init() -> void:
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE      # a slide on it scrolls the page
	card.visible = false
	add_child(card)
	tapped.connect(_tap)
	card.act.connect(func(_what: StringName) -> void: show_card([]))


func show_card(which: Array) -> void:
	_open = which
	changed.emit()


## "The Pale Rat", "Tunnel rat": first letter large, no "a" in front of an ordinary creature's name.
static func cap(n: String) -> String:
	return n.left(1).to_upper() + n.substr(1)


func refresh(s: GameState, p: PlayerModel, width: float) -> float:
	_words.clear()
	_lines.clear()
	_items.clear()
	card.visible = false
	var slain := 0
	var all := 0
	var found := 0
	var y := 44.0
	for a: Dictionary in Journal.areas():
		y = _head(str(a.area), y)
		for m: Array in a.mobs:
			var type := StringName(m[0])
			var n := int(p.kills.get(type, 0))
			all += 1
			slain += 1 if n > 0 else 0
			var drops := Journal.drops_of(s, p, type)
			y = _mob(s.monster_def(type), str(m[1]), "×%d%s" % [n, " · first " + str(p.first_kill[type]) if p.first_kill.has(type) else ""] if n > 0 else "Not yet slain", y, width)
			var x := INDENT
			for id in drops:
				var got := Journal.got(p, id)
				found += 1 if got else 0
				var w := UiTheme.text_width(self, UiTheme.item_name(id), SMALL) + (26.0 if got else 0.0)
				if x > INDENT and x + w > width:
					x = INDENT
					y += 36.0
				_items.append([Rect2(x, y, w, 34), type, id, got])
				x += w + 19.0
			if drops.is_empty():
				_word(Vector2(INDENT, y), "Nothing for your class.", SMALL, UiTheme.DIM)
			y += 46.0
			_lines.append(y)
			if _open.size() == 2 and _open[0] == type:
				card.show_found(p, _open[1], s.monster_def(type), Journal.got(p, _open[1]))
				card.visible = true
				card.position = Vector2(0, y + 8.0)
				y += card.fit(width) + 16.0
	_word(Vector2(0, 6), "Named and rares: %d/%d slain · items found %d/%d" % [slain, all, found, _items.size()], SMALL, UiTheme.DIM)
	y = _head("Creatures", y)
	var rest := _others(s, p)
	if rest.is_empty():
		_word(Vector2(0, y + 10), "Nothing slain yet.", SMALL, UiTheme.DIM)
		y += 52.0
	for q: Array in rest:
		_word(Vector2(0, y + 10), q[0], SMALL, UiTheme.INK)
		_word(Vector2(0, y + 10), "×%d" % q[1], SMALL, UiTheme.DIM, width)
		y += 52.0
		_lines.append(y)
	size = Vector2(width, y + 6.0)
	queue_redraw()
	return size.y


func _head(words: String, y: float) -> float:
	_word(Vector2(0, y + 18), words, 24, Color("#f2eee4"))
	return y + 58.0


func _mob(d: MonsterDef, tag: String, count: String, y: float, width: float) -> float:
	var who := cap(d.display_name)
	_word(Vector2(0, y + 10), who, SMALL, UiTheme.INK)
	_word(Vector2(UiTheme.text_width(self, who + " ", SMALL), y + 12), tag, UiTheme.SMALL, UiTheme.DIM)
	_word(Vector2(0, y + 10), count, SMALL, UiTheme.DIM, width)
	return y + 44.0


## Everything that isn't named or rare, most killed first; kinds that share a name count together.
static func _others(s: GameState, p: PlayerModel) -> Array:
	var by := {}
	for type: StringName in p.kills:
		var d := s.monster_def(type)
		if d and d.rank == MonsterDef.Rank.NORMAL:
			var n := cap(d.display_name.trim_prefix("a ").trim_prefix("an "))
			by[n] = int(by.get(n, 0)) + int(p.kills[type])
	var out := by.keys().map(func(n: String) -> Array: return [n, by[n]])
	out.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
	return out


func _word(at: Vector2, text: String, font_size: int, color: Color, right := 0.0) -> void:
	_words.append([at, text, font_size, color, right])


## Where an item's name stands, for whoever wants to tap it.
func spot(id: StringName) -> Rect2:
	for q: Array in _items:
		if q[2] == id:
			return q[0]
	return Rect2()


func _tap(at: Vector2) -> void:
	for q: Array in _items:
		if (q[0] as Rect2).grow_individual(8, 10, 8, 14).has_point(at):
			show_card([] if _open == [q[1], q[2]] else [q[1], q[2]])
			return


func _draw() -> void:
	var font := get_theme_default_font()
	for w: Array in _words:
		var at := Vector2(w[0].x, w[0].y + font.get_ascent(w[2]))
		if w[4] > 0.0:
			draw_string(font, at, w[1], HORIZONTAL_ALIGNMENT_RIGHT, w[4], w[2], w[3])
		else:
			draw_string(font, at, w[1], HORIZONTAL_ALIGNMENT_LEFT, -1, w[2], w[3])
	for y in _lines:
		draw_line(Vector2(0, y), Vector2(size.x, y), UiTheme.IRON_DIM, 2.0)
	for q: Array in _items:
		var r: Rect2 = q[0]
		var on: bool = _open == [q[1], q[2]]
		var c := Color(UiTheme.rarity_color(UiTheme.item(q[2]).rarity), 1.0 if q[3] or on else 0.5)
		draw_string(font, r.position + Vector2(0, font.get_ascent(SMALL)), UiTheme.item_name(q[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, SMALL, c)
		draw_dashed_line(Vector2(r.position.x, r.end.y - 2), Vector2(r.end.x - (26.0 if q[3] else 0.0), r.end.y - 2), c, 2.0, 3.0)
		if q[3]:
			draw_polyline(PackedVector2Array([Vector2(r.end.x - 19, r.position.y + 17), Vector2(r.end.x - 13, r.position.y + 23), Vector2(r.end.x - 2, r.position.y + 9)]), FOUND, 3.0, true)
		if on:
			draw_rect(r.grow(5), Color("#8a857a"), false, 2.0)
