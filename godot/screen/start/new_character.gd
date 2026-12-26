class_name NewCharacter
extends Control
## The start screen's page for making a character: its class shown big, who it is, a name, all the classes as pictures.
## Also asks a character from before there were names for one (naming): the same page without the classes.

signal back
signal create(id: StringName, words: String)      # words: "" = it stays nameless (only when naming)
signal play_old(id: StringName)                     # that class already has a character

# Tanks, healers, helpers, casters, blades: the kinds stand together.
const ORDER: Array[StringName] = [&"warrior", &"paladin", &"shadowknight", &"cleric", &"druid", &"shaman", &"bard", &"enchanter",
	&"wizard", &"magician", &"necro", &"rogue", &"ranger", &"monk"]
const FACES := "res://assets/icons/classes"
const SIDE := 32.0
const GAP := 8.0
const COLS := 5
const FIELD_H := 72.0
const PC_COL := 860.0                    # PC: a column in the middle

var pick := &"warrior"
var naming := false
var _defs := {}
var _levels := {}
var _sheet: Texture2D = load(FACES + ".png")
var _boxes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FACES + ".json"))
var _tiles: Array[Tile] = []
var _back := UiTheme.TouchButton.new()
var _title: Label
var _name: Label
var _who: Label
var _about: Label
var _note: Label
var _field := NameField.new()
var _dice := UiTheme.TouchButton.new()
var _go := UiTheme.TouchButton.new()
var _later := UiTheme.TouchButton.new()
var _well := Rect2()


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP


func _ready() -> void:
	_back.mark = &"back"
	_back.position = Vector2(24, 20)
	_back.size = Vector2(76, 76)
	_back.pressed.connect(func() -> void: back.emit())
	add_child(_back)
	_title = UiTheme.label(self, 36, UiTheme.INK)
	_title.position = Vector2(124, 34)
	_name = UiTheme.label(self, 38, UiTheme.INK)
	_who = UiTheme.label(self, 24, UiTheme.COPPER)
	_about = UiTheme.label(self, 24, UiTheme.DIM, true)
	_note = UiTheme.label(self, 22, UiTheme.FRESH)
	add_child(_field)
	_dice.text = "Random"
	_dice.font_size = 24
	_dice.pressed.connect(func() -> void:
		_field.put(CharName.made_up())
		_note.text = "")
	add_child(_dice)
	for id in ORDER:
		if not PlayerSwitch.has_class(id):
			continue
		_defs[id] = load(PlayerSwitch.CLASSES % id)
		var t := Tile.new()
		t.id = id
		t.words = _defs[id].display_name
		t.page = self
		t.pressed.connect(turn_to.bind(id))
		add_child(t)
		_tiles.append(t)
	_go.main = true
	_go.font_size = 34
	_go.pressed.connect(_done)
	add_child(_go)
	_later.text = "Not now"
	_later.font_size = 26
	_later.pressed.connect(func() -> void: create.emit(pick, ""))
	add_child(_later)


## levels: class -> its character's level. Opens on the first class without one, or on `id` to name that character.
func open(levels: Dictionary, id := &"") -> void:
	_levels = levels
	naming = id != &""
	_field.put("")
	_note.text = ""
	visible = true
	var free := ORDER.filter(func(c: StringName) -> bool: return not levels.has(c))
	turn_to(id if naming else free[0] if not free.is_empty() else ORDER[0])


func turn_to(id: StringName) -> void:
	pick = id
	place()


func place() -> void:
	if not visible or _defs.is_empty():
		return
	var left := roundf((size.x - PC_COL) / 2.0) + SIDE if Pc.on else SIDE
	var w := (PC_COL if Pc.on else size.x) - SIDE * 2.0
	_back.position.x = left - 8.0
	_title.position.x = left + 92.0
	var d: ClassDef = _defs[pick]
	var has := _levels.has(pick) and not naming
	var low := minf(size.y, 1500.0)                      # on a very tall page it all stays within a thumb's reach
	var tile_h := clampf((low - 850.0) / 3.0, 124.0, 150.0)
	var rows := 0.0 if naming else 3.0 * (tile_h + GAP)
	var foot := low - 116.0
	var y := foot - 18.0 - rows
	var tw := (w - GAP * (COLS - 1)) / COLS
	for i in _tiles.size():
		var t := _tiles[i]
		t.visible = not naming
		@warning_ignore("integer_division")
		t.position = Vector2(left + (i % COLS) * (tw + GAP), y + (i / COLS) * (tile_h + GAP))
		t.size = Vector2(tw, tile_h)
		t.on = t.id == pick
		t.level = int(_levels.get(t.id, 0))
		t.queue_redraw()
	if naming:
		y = minf(y, 880.0)
	y -= 36.0
	_note.position = Vector2(left, y)
	y -= FIELD_H + 6.0
	_field.visible = not has
	_dice.visible = not has
	_field.position = Vector2(left, y)
	_field.size = Vector2(w - 150.0, FIELD_H)
	_dice.position = Vector2(left + w - 142.0, y)
	_dice.size = Vector2(142, FIELD_H)
	y -= 80.0
	_about.position = Vector2(left, y)
	_about.size = Vector2(w, 70)
	_about.text = d.blurb
	y -= 58.0
	_name.position = Vector2(left, y)
	_name.text = d.display_name
	_who.text = "Level %d" % _levels[pick] if naming else "%s · Solo: %s" % [d.role, d.solo]
	_who.position = Vector2(left + w - UiTheme.text_width(self, _who.text, 24), y + 13)
	_well = Rect2(left, 112, w, y - 128)
	_title.text = "Name your %s" % d.display_name if naming else "New character"
	if has:
		_note.text = "You already have a %s." % d.display_name
	elif _note.text.begins_with("You already"):
		_note.text = ""
	_go.text = "Save and play" if naming else "Play your %s (level %d)" % [d.display_name, _levels[pick]] if has else "Create " + d.display_name
	_later.visible = naming
	var half := (w - GAP) * 0.34 if naming else 0.0
	_later.position = Vector2(left, foot)
	_later.size = Vector2(half, 92)
	_go.position = Vector2(left + (half + GAP if naming else 0.0), foot)
	_go.size = Vector2(w - (half + GAP if naming else 0.0), 92)
	queue_redraw()


func _done() -> void:
	if _levels.has(pick) and not naming:
		play_old.emit(pick)
		return
	var words := CharName.clean(_field.text())
	if words == "":
		_note.text = Pc.words("Type a name first, or tap Random.")
		return
	create.emit(pick, words)


## A class's picture standing on a box's floor, whole screen pixels a picture pixel, as big as fits.
func face(on: Control, id: StringName, box: Rect2, most: float) -> void:
	var b: Array = _boxes.get(String(id), [])
	if b.is_empty():
		return
	var to := on.get_global_transform_with_canvas()
	var ui := maxf(0.01, to.get_scale().x)
	var k := maxf(1.0, floorf(minf(most, minf(box.size.x / b[2], box.size.y / b[3])) * ui)) / ui
	var sz := Vector2(b[2], b[3]) * k
	var at := Vector2(box.get_center().x - sz.x / 2.0, box.end.y - sz.y)
	on.draw_texture_rect_region(_sheet, Rect2(to.affine_inverse() * (to * at).round(), sz), Rect2(b[0], b[1], b[2], b[3]))


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.02, 0.02, 0.027, 0.95))
	draw_style_box(UiTheme.box(Color(0.05, 0.05, 0.06, 0.6), UiTheme.IRON_DIM), _well)
	draw_set_transform(Vector2(_well.get_center().x, _well.end.y - 30.0), 0.0, Vector2(1.0, 0.3))
	draw_circle(Vector2.ZERO, 100.0, Color(0, 0, 0, 0.5))
	draw_set_transform(Vector2.ZERO)
	face(self, pick, Rect2(_well.position + Vector2(20, 14), _well.size - Vector2(40, 42)), 14.0)


## One class: its picture and name; the level of the character you already have.
class Tile:
	extends UiTheme.TouchButton

	var id: StringName
	var words := ""
	var level := 0
	var on := false
	var page: NewCharacter

	func _draw() -> void:
		draw_style_box(UiTheme.box(UiTheme.MAIN if on else UiTheme.BUTTON_DOWN if _down else UiTheme.BUTTON, UiTheme.COPPER if on else UiTheme.IRON, 3 if on else 2), Rect2(Vector2.ZERO, size))
		page.face(self, id, Rect2(4, 8, size.x - 8, size.y - 46), 4.0)
		var font := get_theme_default_font()
		var fs := 20
		while fs > 14 and UiTheme.text_width(self, words, fs) > size.x - 8.0:
			fs -= 1
		draw_string(font, Vector2((size.x - UiTheme.text_width(self, words, fs)) / 2.0, size.y - 13.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color.WHITE if on else UiTheme.INK)
		if level > 0:
			draw_string(font, Vector2(8, 22), str(level), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UiTheme.FRESH)
