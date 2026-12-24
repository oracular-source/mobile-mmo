class_name ClassPicker
extends Control
## A plain, temporary class picker (the Grave-iron character select replaces it later, MENU1): every class with its standing
## picture, name, role and the level of its saved character. Tap one to play it now (player_switch.gd does the swap).
## Opened from the Dev menu. Classes whose pictures or data aren't exported yet show dimmed and can't be picked.

signal picked(id: StringName)

const SHEET := "res://assets/icons/classes"
const COLS := 2
const GAP := 8.0
const TOP := 84.0
const BOTTOM := 104.0

var _tiles: Array[Tile] = []
var _title: Label
var _close: UiTheme.TouchButton
var _sheet: Texture2D
var _boxes := {}


func _ready() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP           # nothing under it hears a tap while it's open
	if ResourceLoader.exists(SHEET + ".png"):
		_sheet = load(SHEET + ".png")
		_boxes = JSON.parse_string(FileAccess.get_file_as_string(SHEET + ".json"))
	_title = UiTheme.label(self, UiTheme.TITLE, UiTheme.INK)
	_title.text = "Pick a class"
	_title.position = Vector2(UiTheme.PAD + 6, 22)
	for id in PlayerSwitch.ORDER:
		var t := Tile.new()
		t.id = id
		t.picker = self
		t.ready_ = PlayerSwitch.has_class(id)
		if t.ready_:
			var c: ClassDef = load(PlayerSwitch.CLASSES % id)
			t.name_text = c.display_name
			t.role = c.role
		else:
			t.name_text = String(id).capitalize()
			t.role = "not ready yet"
		t.pressed.connect(func() -> void: _pick(id))
		add_child(t)
		_tiles.append(t)
	_close = UiTheme.TouchButton.new()
	_close.text = "Close"
	_close.font_size = UiTheme.HEAD
	_close.pressed.connect(func() -> void: visible = false)
	add_child(_close)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), UiTheme.PANEL)


## page: the HUD page's size (720 wide).
func layout(page: Vector2) -> void:
	size = page
	var w := (page.x - UiTheme.PAD * 2 - GAP) / COLS
	var rows := ceili(float(_tiles.size()) / COLS)
	var h := minf(170.0, (page.y - TOP - BOTTOM - GAP * (rows - 1)) / rows)
	for i in _tiles.size():
		_tiles[i].position = Vector2(UiTheme.PAD + (i % COLS) * (w + GAP), TOP + (i / COLS) * (h + GAP))
		_tiles[i].size = Vector2(w, h)
	_close.size = Vector2(240, 80)
	_close.position = Vector2((page.x - 240) / 2.0, page.y - BOTTOM + 12)


## now: the class being played; levels: class id -> its saved character's level.
func open(now: StringName, levels: Dictionary) -> void:
	for t in _tiles:
		t.current = t.id == now
		t.level = int(levels.get(t.id, 0))
		t.queue_redraw()
	visible = true


func _pick(id: StringName) -> void:
	visible = false
	picked.emit(id)


func draw_face(on: Control, id: StringName, box: Rect2) -> void:
	if _sheet == null or not _boxes.has(String(id)):
		return
	var b: Array = _boxes[String(id)]
	var src := Rect2(b[0], b[1], b[2], b[3])
	# whole screen pixels per picture pixel, as big as fits (crisp: the page itself is scaled to the phone)
	var to_screen := on.get_global_transform_with_canvas()
	var s := maxf(0.01, to_screen.get_scale().x)
	var z := maxf(1.0, floorf(minf(box.size.x / src.size.x, box.size.y / src.size.y) * s))
	var sz := src.size * z / s
	var at := to_screen.affine_inverse() * (to_screen * (box.get_center() - sz / 2.0)).round()
	on.draw_texture_rect_region(_sheet, Rect2(at, sz), src)


## One class: picture, name, role, level. Hears real touches like UiTheme.TouchButton (the first finger only rule).
class Tile:
	extends Control

	signal pressed

	var id: StringName
	var picker: ClassPicker
	var name_text := ""
	var role := ""
	var level := 0
	var current := false
	var ready_ := true
	var _down := false

	func _gui_input(e: InputEvent) -> void:
		if not e is InputEventScreenTouch or not ready_:
			return
		accept_event()
		if e.pressed:
			_down = true
		elif _down:
			_down = false
			if Rect2(Vector2.ZERO, size).has_point(e.position):
				pressed.emit()
		queue_redraw()

	func _draw() -> void:
		var fill := UiTheme.BUTTON_DOWN if _down else UiTheme.WELL_FULL if ready_ else UiTheme.WELL
		draw_style_box(UiTheme.box(fill, UiTheme.BONE if current else UiTheme.IRON, 3 if current else 2), Rect2(Vector2.ZERO, size))
		var pic := Rect2(8, 8, size.y - 16, size.y - 16)
		draw_rect(pic, UiTheme.WELL)
		picker.draw_face(self, id, pic)
		var x := pic.end.x + 14
		var font := get_theme_default_font()
		var ink := UiTheme.INK if ready_ else UiTheme.DIM
		var fs := UiTheme.HEAD                 # a long name (Shadow Knight) steps down a size until it fits
		while fs > UiTheme.SMALL and font.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > size.x - x - 6:
			fs -= 2
		draw_string(font, Vector2(x, size.y * 0.36), name_text, HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 6, fs, ink)
		draw_string(font, Vector2(x, size.y * 0.58), role, HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 6, UiTheme.SMALL, UiTheme.DIM)
		var lv := "playing now" if current else ("Level %d" % level if level > 0 else "new") if ready_ else ""
		draw_string(font, Vector2(x, size.y * 0.80), lv, HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 6, UiTheme.SMALL, UiTheme.FRESH if current else ink)
