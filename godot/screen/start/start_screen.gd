class_name StartScreen
extends Control
## The first thing you see (index.html #intro, js/main.js renderPick): pick a class, see who it is, Play. The world stands still
## behind it. Also opened from the game to change class (hud.open(&"class")): the button then says "Back to game" while the
## class you're playing is picked. One character a class; deleting one takes two taps. MENU1's new look replaces this later.

signal play(id: StringName)              # start, or go on, as this class
signal delete_character(id: StringName)

# The web's order.
const ORDER: Array[StringName] = [&"druid", &"warrior", &"rogue", &"necro", &"cleric", &"enchanter", &"paladin", &"shadowknight",
	&"wizard", &"magician", &"ranger", &"monk", &"shaman", &"bard"]
const FACES := "res://assets/icons/classes"
const CHANGES := "res://game/data/changes.json"
const COLS := 4
const W := 664.0
const SIDE := 32.0
const GAP := 8.0
const TILE_H := 86.0
const INFO_H := 168.0
const PIC := Vector2(135, 142)
const NEWS_H := 420.0

var _panel := Control.new()
var _tiles: Array[Tile] = []
var _news := UiScroll.new()
var _news_button: UiTheme.TouchButton
var _go: UiTheme.TouchButton
var _delete: DeleteButton
var _title: Label
var _sub: Label
var _name: Label
var _who: Label
var _about: Label
var _tip: Label
var _picked := &"warrior"
var _playing := &""                      # who you are right now, "" = the game hasn't begun
var _levels := {}
var _defs := {}
var _sheet: Texture2D
var _boxes := {}
var _news_open := false
var _info_y := 0.0


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP           # nothing under it hears a tap
	_sheet = load(FACES + ".png")
	_boxes = JSON.parse_string(FileAccess.get_file_as_string(FACES + ".json"))
	add_child(_panel)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.draw.connect(_draw_panel)
	_title = UiTheme.label(_panel, 36, UiTheme.INK)
	_title.text = "Oren's Eye"
	_sub = UiTheme.label(_panel, UiTheme.BODY, UiTheme.DIM)
	_sub.text = "Prototype %s · pick a class" % BuildStamp.ID
	for id in ORDER:
		if not PlayerSwitch.has_class(id):
			continue
		_defs[id] = load(PlayerSwitch.CLASSES % id)
		var t := Tile.new()
		t.id = id
		t.def = _defs[id]
		t.pressed.connect(func() -> void:
			_picked = id
			_show())
		_panel.add_child(t)
		_tiles.append(t)
	_name = UiTheme.label(_panel, UiTheme.HEAD, UiTheme.INK)
	_who = UiTheme.label(_panel, UiTheme.BODY, UiTheme.DIM)
	_about = UiTheme.label(_panel, UiTheme.BODY, UiTheme.DIM, true)
	_go = UiTheme.TouchButton.new()
	_go.main = true
	_go.font_size = 32
	_go.pressed.connect(func() -> void:
		visible = false
		play.emit(_picked))
	_panel.add_child(_go)
	_delete = DeleteButton.new()
	_delete.font_size = UiTheme.BODY
	_delete.pressed.connect(func() -> void:
		if _delete.armed:
			delete_character.emit(_picked)
		else:
			_delete.armed = true
			_delete.text = "Tap again to delete your level %d %s for good" % [_levels[_picked], _defs[_picked].display_name])
	_panel.add_child(_delete)
	_news_button = UiTheme.TouchButton.new()
	_news_button.text = "What's new"
	_news_button.pressed.connect(func() -> void:
		_news_open = not _news_open
		if _news_open:
			_fill_news()
		_show())
	_panel.add_child(_news_button)
	_panel.add_child(_news)
	_tip = UiTheme.label(_panel, UiTheme.BODY, UiTheme.DIM)
	_tip.text = "New here? Menu, Settings, Help."


func is_open() -> bool:
	return visible


## playing: the class you are now, "" before the game begins; levels: class id -> its character's level, for those that exist.
func open(playing: StringName, picked: StringName, levels: Dictionary) -> void:
	_playing = playing
	_picked = picked
	_levels = levels
	_news_open = false
	visible = true
	_show()


## A character is gone: the same screen without it.
func set_levels(levels: Dictionary) -> void:
	_levels = levels
	_show()


func layout(page: Vector2) -> void:
	size = page
	if visible:
		_show()


func _show() -> void:
	var w := W - SIDE * 2.0
	_title.position = Vector2(SIDE, 28)
	_sub.position = Vector2(SIDE, 108)
	var y := 152.0
	var tw := (w - GAP * (COLS - 1)) / COLS
	for i in _tiles.size():
		var t := _tiles[i]
		@warning_ignore("integer_division")
		t.position = Vector2(SIDE + (i % COLS) * (tw + GAP), y + (i / COLS) * (TILE_H + GAP))
		t.size = Vector2(tw, TILE_H)
		t.on = t.id == _picked
		t.level = int(_levels.get(t.id, 0))
		t.queue_redraw()
	y += ceilf(_tiles.size() / float(COLS)) * (TILE_H + GAP) + 6.0
	_info_y = y
	var d: ClassDef = _defs[_picked]
	var lv := int(_levels.get(_picked, 0))
	var x := SIDE + PIC.x + 28.0
	_name.text = d.display_name + (" · Lv %d" % lv if lv > 0 else "")
	_name.position = Vector2(x, y + 14)
	_who.text = "%s · Solo: %s" % [d.role, d.solo]
	_who.position = Vector2(x, y + 52)
	_about.text = d.blurb
	_about.position = Vector2(x, y + 86)
	_about.size = Vector2(SIDE + w - x - 12, 70)
	y += INFO_H + 22.0
	_go.text = "Back to game" if _picked == _playing else "Play " + d.display_name
	_place(_go, y, 82.0)
	y += 90.0
	_delete.visible = lv > 0
	if _delete.visible:
		_delete.armed = false
		_delete.text = "Delete this " + d.display_name
		_place(_delete, y, 64.0)
		y += 72.0
	y += 8.0
	_place(_news_button, y, 68.0)
	y += 68.0
	_news.visible = _news_open
	if _news_open:
		_news.position = Vector2(SIDE + 12, y + 6)
		_news.size = Vector2(w - 24, minf(NEWS_H, size.y - y - 90.0))
		y += _news.size.y + 6.0
	_tip.position = Vector2(SIDE, y + 14)
	y += 62.0
	_panel.size = Vector2(W, y)
	_panel.position = ((size - _panel.size) / 2.0).round()
	_panel.queue_redraw()
	queue_redraw()


func _place(c: Control, y: float, h: float) -> void:
	c.position = Vector2(SIDE, y)
	c.size = Vector2(W - SIDE * 2.0, h)
	c.queue_redraw()


func _fill_news() -> void:
	_news.size = Vector2(W - SIDE * 2.0 - 24, NEWS_H)
	var pg := UiPage.new(_news)
	for day: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(CHANGES)):
		pg.text(day.date, UiTheme.BODY, UiTheme.COPPER, 6.0)
		for line: String in day["items"]:
			pg.text("·  " + line, UiTheme.SMALL, UiTheme.INK, 6.0)
		pg.y += 10.0
	pg.done()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.027, 0.9))


func _draw_panel() -> void:
	UiTheme.draw_panel(_panel)
	_panel.draw_line(Vector2(SIDE, 94), Vector2(W - SIDE, 94), UiTheme.IRON_DIM, 2.0)
	_panel.draw_style_box(UiTheme.box(UiTheme.BUTTON, UiTheme.IRON_DIM), Rect2(SIDE, _info_y, W - SIDE * 2.0, INFO_H))
	var pic := Rect2(Vector2(SIDE + 13, _info_y + 13), PIC)
	_panel.draw_style_box(UiTheme.box(UiTheme.WELL_FULL, UiTheme.IRON), pic)
	var b: Array = _boxes.get(String(_picked), [])
	if b.is_empty():
		return
	var src := Rect2(b[0], b[1], b[2], b[3])
	var to := _panel.get_global_transform_with_canvas()     # whole screen pixels per picture pixel, as big as fits
	var s := maxf(0.01, to.get_scale().x)
	var sz := src.size * maxf(1.0, floorf(minf((pic.size.x - 4) / src.size.x, (pic.size.y - 4) / src.size.y) * s)) / s
	_panel.draw_texture_rect_region(_sheet, Rect2(to.affine_inverse() * (to * (pic.get_center() - sz / 2.0)).round(), sz), src)


## One class: its name, and its level or what it does.
class Tile:
	extends UiTheme.TouchButton

	var id: StringName
	var def: ClassDef
	var level := 0
	var on := false

	func _draw() -> void:
		draw_style_box(UiTheme.box(UiTheme.MAIN if on else UiTheme.BUTTON_DOWN if _down else UiTheme.BUTTON, UiTheme.COPPER if on else UiTheme.IRON, 3 if on else 2), Rect2(Vector2.ZERO, size))
		var fs := UiTheme.BODY
		while fs > 16 and UiTheme.text_width(self, def.display_name, fs) > size.x - 10.0:      # Shadow Knight steps down until it fits
			fs -= 1
		_middle(def.display_name, 36, fs, Color.WHITE if on else UiTheme.INK)
		_middle("Lv %d" % level if level > 0 else def.role, 64, UiTheme.SMALL, UiTheme.DIM)

	func _middle(words: String, y: float, fs: int, c: Color) -> void:
		draw_string(get_theme_default_font(), Vector2((size.x - UiTheme.text_width(self, words, fs)) / 2.0, y), words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, c)


class DeleteButton:
	extends UiTheme.TouchButton

	var armed := false:
		set(v):
			armed = v
			queue_redraw()

	func _draw() -> void:
		draw_style_box(UiTheme.box(Color("#5a1f1f") if armed else Color.TRANSPARENT, Color("#a84444") if armed else UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
		var font := get_theme_default_font()
		var y := (size.y + font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
		draw_string(font, Vector2((size.x - UiTheme.text_width(self, text, font_size)) / 2.0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("#ffd0d0") if armed else UiTheme.DIM)
