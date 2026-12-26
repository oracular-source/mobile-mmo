class_name StartScreen
extends Control
## The first thing you see (MENU1, the owner's picks Dec 25): the title, your characters round the campfire, Play for the one
## you played last. New character is its own page (new_character.gd). The world stands still behind it. Also opened from the
## game to change character (hud.open(&"class")): Play then says "Back to game" for the one you are. One character a class.

signal play(id: StringName, words: String)         # start, or go on, as this class; words: the name just given, "" = none
signal delete_character(id: StringName)
signal settings_pressed

const CHANGES := "res://game/data/changes.json"
const SIDE := 32.0
const FOOT := 322.0                      # the panel with Play, from the bottom of the page
const FOOT_EMPTY := 236.0
const PC_COL := 820.0                    # PC: the words and buttons keep to a column in the middle
const DARK := Color(0.03, 0.03, 0.04)

var fire := Campfire.new()
var title := GameTitle.new()
var maker := NewCharacter.new()
var _shade := Control.new()              # the night behind the title and the panel
var _name: Label
var _about: Label
var _build: Label
var _go := UiTheme.TouchButton.new()
var _new := UiTheme.TouchButton.new()
var _news_button := UiTheme.TouchButton.new()
var _settings := UiTheme.TouchButton.new()
var _delete := DeleteButton.new()
var _rename := UiTheme.TouchButton.new()
var _news := Control.new()
var _news_head: Label
var _left := 0.0                         # where the column begins, and how wide it is: the whole page on a phone
var _col := 720.0
var _news_page := UiScroll.new()
var _news_shut := UiTheme.TouchButton.new()
var _picked := &""
var _playing := &""                      # who you are right now, "" = the game hasn't begun
var _chars := {}                         # class -> {level, name, asked, area, worn}


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP           # nothing under it hears a tap
	add_child(fire)
	fire.picked.connect(func(id: StringName) -> void:
		_picked = id
		fire.turn_to(id)
		_show())
	_shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_shade.draw.connect(_draw_shade)
	add_child(_shade)
	add_child(title)
	_name = UiTheme.label(self, 36, UiTheme.INK)
	_about = UiTheme.label(self, 26, UiTheme.DIM)
	_build = UiTheme.label(self, 18, UiTheme.DIM)
	_build.text = BuildStamp.ID
	_build.modulate.a = 0.6
	_button(_go, 38, _press_play)
	_go.main = true
	_button(_new, 26, func() -> void: maker.open(_levels()))
	_new.text = "New character"
	_button(_news_button, 26, func() -> void:
		_news.visible = true
		_fill_news())
	_news_button.text = "What's new"
	_button(_settings, 24, func() -> void: settings_pressed.emit())
	_settings.text = "Settings"
	_button(_delete, 22, func() -> void:
		if _delete.armed:
			delete_character.emit(_picked)
		else:
			_delete.armed = true
			_show())
	_button(_rename, 22, func() -> void: maker.open(_levels(), _picked))
	_rename.text = "Name"
	maker.visible = false
	add_child(maker)
	maker.back.connect(func() -> void: maker.visible = false)
	maker.create.connect(_start)
	maker.play_old.connect(func(id: StringName) -> void:
		maker.visible = false
		_picked = id
		fire.turn_to(id)
		_show()
		_press_play())
	_news.visible = false
	_news.mouse_filter = Control.MOUSE_FILTER_STOP
	_news.draw.connect(func() -> void:
		_news.draw_rect(Rect2(Vector2.ZERO, _news.size), Color(0.02, 0.02, 0.027, 0.95)))
	add_child(_news)
	_news_head = UiTheme.label(_news, 36, UiTheme.INK)
	_news_head.text = "What's new"
	_news_head.position = Vector2(124, 34)
	_news_shut.mark = &"back"
	_news_shut.position = Vector2(24, 20)
	_news_shut.size = Vector2(76, 76)
	_news_shut.pressed.connect(func() -> void: _news.visible = false)
	_news.add_child(_news_shut)
	_news.add_child(_news_page)


func _button(b: UiTheme.TouchButton, fs: int, does: Callable) -> void:
	b.font_size = fs
	b.pressed.connect(does)
	add_child(b)


func is_open() -> bool:
	return visible


## playing: the class you are now, "" before the game begins; picked: who stands; chars: see _chars.
func open(playing: StringName, picked: StringName, chars: Dictionary) -> void:
	_playing = playing
	_picked = picked
	maker.visible = false
	_news.visible = false
	visible = true
	set_characters(chars)


## A character is gone: the same screen without it.
func set_characters(chars: Dictionary) -> void:
	_chars = chars
	_delete.armed = false
	var all: Array[Dictionary] = []
	for id: StringName in chars:
		all.append({"id": id, "name": _called(id), "level": chars[id].level, "worn": chars[id].worn})
	all.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.level > b.level or a.level == b.level and String(a.id) < String(b.id))
	if not chars.has(_picked):
		_picked = all[0].id if not all.is_empty() else &""
	layout(size)
	fire.show_all(all, _picked)


func layout(page: Vector2) -> void:
	size = page
	if not visible:
		return
	for c: Control in [fire, _shade, maker, _news]:
		c.size = page
	_left = roundf((page.x - PC_COL) / 2.0) if Pc.on else 0.0
	_col = PC_COL if Pc.on else page.x
	title.position = Vector2((page.x - title.size.x) / 2.0, clampf((page.y - 1100.0) * 0.35, 24.0, 110.0))
	var under := title.position.y + title.size.y
	fire.fire_y = under + (_foot() - under) * 0.5 + 10.0
	fire.place()
	_news_page.position = Vector2(_left + SIDE, 124)
	_news_page.size = Vector2(_col - SIDE * 2.0, page.y - 150)
	_news_shut.position.x = _left + 24
	_news_head.position.x = _left + 124
	maker.place()
	title.queue_redraw()
	_show()


func _foot() -> float:
	return size.y - (FOOT if _picked != &"" else FOOT_EMPTY)


func _levels() -> Dictionary:
	var out := {}
	for id: StringName in _chars:
		out[id] = _chars[id].level
	return out


func _class_name(id: StringName) -> String:
	return (load(PlayerSwitch.CLASSES % id) as ClassDef).display_name


func _called(id: StringName) -> String:
	return _chars[id].name if _chars[id].name != "" else _class_name(id)


func _show() -> void:
	var w := _col - SIDE * 2.0
	var some := _picked != &""
	for c: Control in [_name, _about, _new, _delete]:
		c.visible = some
	_rename.visible = some and _chars[_picked].name == ""
	_build.position = Vector2(size.x - SIDE - UiTheme.text_width(self, _build.text, 18), 10)
	if some:
		var c: Dictionary = _chars[_picked]
		_name.text = _called(_picked)
		_name.position = Vector2(_left + SIDE, size.y - 304)
		_about.text = "Level %d%s%s" % [c.level, " " + _class_name(_picked) if c.name != "" else "", " · " + c.area if c.area != "" else ""]
		_about.position = Vector2(_left + SIDE, size.y - 256)
		_delete.text = Pc.words("Tap again: gone for good") if _delete.armed else "Delete"
		var dw := 300.0 if _delete.armed else 118.0
		_about.visible = not _delete.armed or UiTheme.text_width(self, _about.text, 26) < w - dw
		_put(_delete, Rect2(_left + _col - SIDE - dw, size.y - 298, dw, 60))
		_put(_rename, Rect2(_left + _col - SIDE - dw - 118, size.y - 298, 110, 60))
	_go.text = "New character" if not some else "Back to game" if _picked == _playing else "Play"
	_put(_go, Rect2(_left + SIDE, size.y - 208, w, 96))
	var y := size.y - 100.0
	if some:
		_put(_new, Rect2(_left + SIDE, y, w * 0.42, 68))
		_put(_news_button, Rect2(_left + SIDE + w * 0.42 + 8, y, w * 0.32, 68))
		_put(_settings, Rect2(_left + SIDE + w * 0.74 + 16, y, w * 0.26 - 16, 68))
	else:
		_put(_news_button, Rect2(_left + SIDE, y, w / 2 - 4, 68))
		_put(_settings, Rect2(_left + SIDE + w / 2 + 4, y, w / 2 - 4, 68))
	_shade.queue_redraw()


func _put(c: Control, r: Rect2) -> void:
	c.position = r.position.round()
	c.size = r.size.round()
	c.queue_redraw()


## The big button. A character from before there were names is asked for one, once.
func _press_play() -> void:
	if _picked == &"":
		maker.open(_levels())
	elif _chars[_picked].name == "" and not _chars[_picked].asked:
		maker.open(_levels(), _picked)
	else:
		_start(_picked, "")


func _start(id: StringName, words: String) -> void:
	maker.visible = false
	visible = false
	fire.show_all([] as Array[Dictionary], &"")          # lets go of everyone's pictures
	play.emit(id, words)


func _fill_news() -> void:
	var pg := UiPage.new(_news_page)
	for day: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(CHANGES)):
		pg.text(day.date, UiTheme.HEAD, UiTheme.COPPER, 6.0)
		for line: String in day["items"]:
			pg.text("·  " + line, 24, UiTheme.INK, 8.0)
		pg.y += 14.0
	pg.done()


func _draw_shade() -> void:
	for i in 12:
		_shade.draw_rect(Rect2(0, 0, size.x, title.position.y + title.size.y + 64.0 - i * 32.0), Color(DARK, 0.07))
	var foot := _foot()
	for i in 8:
		_shade.draw_rect(Rect2(0, foot - 60.0 + i * 10.0, size.x, 10), Color(DARK, 0.1 + i * 0.1))
	_shade.draw_rect(Rect2(0, foot + 20.0, size.x, size.y - foot), Color(DARK, 0.93))


class DeleteButton:
	extends UiTheme.TouchButton

	var armed := false:
		set(v):
			armed = v
			queue_redraw()

	func _draw() -> void:
		draw_style_box(UiTheme.box(Color("#5a1f1f") if armed else UiTheme.BUTTON, Color("#a84444") if armed else UiTheme.IRON_DIM), Rect2(Vector2.ZERO, size))
		var font := get_theme_default_font()
		var y := (size.y + font.get_ascent(font_size) - font.get_descent(font_size)) / 2.0
		draw_string(font, Vector2((size.x - UiTheme.text_width(self, text, font_size)) / 2.0, y), text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color("#ffd0d0") if armed else UiTheme.DIM)
